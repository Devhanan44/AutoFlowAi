import json
import math
import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from shutil import which
from typing import Any

from google import genai
from google.genai import errors, types
from PIL import Image
import pytesseract

from app.core.config import settings

GEMINI_MODEL = "gemini-2.5-flash"
FUEL_PRICE_PKR_PER_LITRE = Decimal("280")
KNOWN_CITIES: dict[str, tuple[float, float]] = {
    "abbottabad": (34.15, 73.22),
    "bahawalpur": (29.40, 71.68),
    "faisalabad": (31.42, 73.08),
    "gilgit": (35.92, 74.31),
    "hunza": (36.32, 74.65),
    "hyderabad": (25.40, 68.36),
    "islamabad": (33.69, 73.06),
    "karachi": (24.86, 67.01),
    "lahore": (31.52, 74.36),
    "malam jabba": (34.80, 72.57),
    "multan": (30.20, 71.47),
    "murree": (33.91, 73.39),
    "naran": (34.91, 73.65),
    "peshawar": (34.02, 71.58),
    "quetta": (30.18, 67.00),
    "skardu": (35.30, 75.63),
    "swat": (35.22, 72.43),
}
CITY_ALIASES = {
    "hunza valley": "hunza",
    "hunza": "hunza",
    "gilgit baltistan": "gilgit",
    "gilgit": "gilgit",
    "islamabad": "islamabad",
    "rawalpindi": "islamabad",
    "lahore": "lahore",
    "karachi": "karachi",
    "skardu": "skardu",
    "murree": "murree",
    "naran kaghan": "naran",
    "naran": "naran",
    "kaghan": "naran",
    "swat": "swat",
    "malam jabba": "malam jabba",
    "faisalabad": "faisalabad",
    "multan": "multan",
    "peshawar": "peshawar",
    "quetta": "quetta",
    "abbottabad": "abbottabad",
    "bahawalpur": "bahawalpur",
    "hyderabad": "hyderabad",
}


@dataclass(frozen=True)
class TripIntent:
    origin: str | None
    destination: str | None
    days: int
    passengers: int
    budget_pkr: Decimal | None
    preferred_category: str | None


def _extract_trip_intent(prompt_text: str) -> TripIntent:
    normalized = prompt_text.casefold()
    city_matches: list[tuple[int, str]] = []
    for alias, city in CITY_ALIASES.items():
        match = re.search(rf"(?<![a-z]){re.escape(alias)}(?![a-z])", normalized)
        if match is not None:
            city_matches.append((match.start(), city))
    city_matches.sort()
    cities: list[str] = []
    for _, city in city_matches:
        if city not in cities:
            cities.append(city)

    days_match = re.search(r"\b(\d{1,2})\s*(?:days?|nights?)\b", normalized)
    passengers_match = re.search(
        r"\b(\d{1,2})\s*(?:passengers?|people|persons?|pax|adults?)\b",
        normalized,
    )
    budget_match = re.search(
        r"(?:budget|under|within|max(?:imum)?)(?:\s*(?:of|is|:))?"
        r"\s*(?:pkr|rs\.?)?\s*([\d,]+)",
        normalized,
    )
    if budget_match is None:
        budget_match = re.search(r"\b([\d,]+)\s*(?:pkr|rs\.?|rupees?)\b", normalized)

    category_match = re.search(r"\b(suv|van|sedan|hatchback)\b", normalized)
    return TripIntent(
        origin=cities[0] if len(cities) > 1 else None,
        destination=cities[-1] if cities else None,
        days=max(1, min(int(days_match.group(1)), 60)) if days_match else 1,
        passengers=max(1, min(int(passengers_match.group(1)), 100))
        if passengers_match
        else 1,
        budget_pkr=Decimal(budget_match.group(1).replace(",", ""))
        if budget_match
        else None,
        preferred_category=category_match.group(1) if category_match else None,
    )


def _round_trip_distance_km(intent: TripIntent) -> int:
    if intent.origin and intent.destination:
        origin = KNOWN_CITIES[intent.origin]
        destination = KNOWN_CITIES[intent.destination]
        latitude_a, longitude_a = map(math.radians, origin)
        latitude_b, longitude_b = map(math.radians, destination)
        latitude_delta = latitude_b - latitude_a
        longitude_delta = longitude_b - longitude_a
        haversine = (
            math.sin(latitude_delta / 2) ** 2
            + math.cos(latitude_a)
            * math.cos(latitude_b)
            * math.sin(longitude_delta / 2) ** 2
        )
        straight_distance = 6371 * 2 * math.asin(math.sqrt(haversine))
        return max(2, round(straight_distance * 1.6 * 2))
    return intent.days * 300


def _fuel_efficiency_km_per_litre(vehicle: dict[str, Any]) -> Decimal:
    category = str(vehicle.get("category", "")).casefold()
    if "suv" in category or "4x4" in category:
        return Decimal("8")
    if "van" in category or "minibus" in category:
        return Decimal("7")
    if "hatch" in category or "compact" in category:
        return Decimal("14")
    if "sedan" in category:
        return Decimal("11")
    return Decimal("10")


def _vehicle_costs(
    vehicle: dict[str, Any],
    days: int,
    distance_km: int,
) -> tuple[Decimal, Decimal, Decimal]:
    base_rate = Decimal(str(vehicle.get("base_rate_per_day", 0)))
    rate_multiplier = Decimal(str(vehicle.get("dynamic_rate_multiplier", 1)))
    rental = (base_rate * rate_multiplier * days).quantize(Decimal("0.01"))
    fuel = (
        Decimal(distance_km)
        / _fuel_efficiency_km_per_litre(vehicle)
        * FUEL_PRICE_PKR_PER_LITRE
    ).quantize(Decimal("1"))
    return rental, fuel, rental + fuel


def _select_vehicle(
    available_vehicles: list[dict[str, Any]],
    intent: TripIntent,
    days: int,
    distance_km: int,
) -> dict[str, Any] | None:
    candidates: list[tuple[tuple[int, int, int, Decimal], dict[str, Any]]] = []
    seat_candidates = [
        vehicle
        for vehicle in available_vehicles
        if int(vehicle.get("seats", 0)) >= intent.passengers
    ]
    if not seat_candidates:
        return None
    for vehicle in seat_candidates:
        rental, _, total = _vehicle_costs(vehicle, days, distance_km)
        under_budget = intent.budget_pkr is None or total <= intent.budget_pkr
        category = str(vehicle.get("category", "")).casefold()
        category_mismatch = int(
            intent.preferred_category is not None
            and intent.preferred_category not in category
        )
        candidates.append(
            (
                (
                    int(not under_budget),
                    category_mismatch,
                    int(vehicle.get("seats", 0)) - intent.passengers
                    if seat_candidates
                    else 0,
                    rental,
                ),
                vehicle,
            )
        )
    if not candidates:
        return None
    return min(candidates, key=lambda item: item[0])[1]


def _fallback_recommendation(
    available_vehicles: list[dict[str, Any]],
    intent: TripIntent,
    distance_km: int | None = None,
    reasoning: str | None = None,
) -> dict[str, Any]:
    days = intent.days
    distance = distance_km or _round_trip_distance_km(intent)
    vehicle = _select_vehicle(available_vehicles, intent, days, distance)
    if vehicle is None:
        reason = (
            "No non-maintenance vehicles are available."
            if not available_vehicles
            else f"No available vehicle has seats for {intent.passengers} passenger(s)."
        )
        return {
            "recommended_vehicle_id": None,
            "vehicle_name": None,
            "estimated_days": days,
            "estimated_distance_km": distance,
            "estimated_fuel_pkr": 0.0,
            "estimated_rental_pkr": 0.0,
            "total_estimated_pkr": 0.0,
            "reasoning": reason,
        }

    rental, fuel, total = _vehicle_costs(vehicle, days, distance)
    vehicle_id = vehicle.get("id")
    vehicle_name = str(vehicle.get("name") or vehicle.get("brand") or "Vehicle")
    default_reasoning = (
        f"Selected {vehicle_name} for {intent.passengers} passenger(s) based on "
        "seat capacity, estimated trip budget, and daily rate."
    )
    if intent.origin and intent.destination:
        default_reasoning += (
            f" Round-trip distance for {intent.origin.title()} to "
            f"{intent.destination.title()} is approximate."
        )
    final_reasoning = reasoning or default_reasoning
    if intent.budget_pkr is not None and total > intent.budget_pkr:
        final_reasoning += " The estimated total exceeds the stated budget."
    return {
        "recommended_vehicle_id": int(vehicle_id) if vehicle_id is not None else None,
        "vehicle_name": vehicle_name,
        "estimated_days": days,
        "estimated_distance_km": distance,
        "estimated_fuel_pkr": float(fuel),
        "estimated_rental_pkr": float(rental),
        "total_estimated_pkr": float(total),
        "reasoning": final_reasoning,
    }


def _gemini_trip_estimate(
    intent: TripIntent,
    fallback_distance: int,
) -> tuple[int, str]:
    safe_trip_details = {
        "origin": intent.origin,
        "destination": intent.destination,
        "days": intent.days,
        "fallback_round_trip_distance_km": fallback_distance,
    }
    prompt = (
        "Estimate a reasonable ROUND-TRIP driving distance in kilometers for the "
        "provided Pakistani city itinerary. Do not invent a vehicle or price. "
        "Return only JSON with keys estimated_distance_km (positive integer) and "
        "reasoning (short string)."
        f"Trip: {json.dumps(safe_trip_details)}."
    )
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )
    except errors.APIError as error:
        raise RuntimeError("The Gemini trip estimation service is unavailable.") from error

    response_text = response.text
    if not response_text:
        raise RuntimeError("Gemini returned an empty trip estimate.")
    try:
        result = json.loads(response_text)
    except json.JSONDecodeError as error:
        raise RuntimeError("Gemini returned invalid trip-estimate JSON.") from error

    raw_distance = result.get("estimated_distance_km")
    if isinstance(raw_distance, bool) or not isinstance(raw_distance, (int, float)):
        raise RuntimeError("Gemini returned an invalid trip distance.")
    estimated_distance = int(raw_distance)
    if not 2 <= estimated_distance <= 20000:
        raise RuntimeError("Gemini returned a trip distance outside supported limits.")
    reasoning = result.get("reasoning")
    if not isinstance(reasoning, str) or not reasoning.strip():
        reasoning = "Gemini provided an approximate round-trip distance estimate."
    return estimated_distance, reasoning.strip()[:500]


def recommend_trip_and_fare(
    prompt_text: str,
    available_vehicles: list[dict[str, Any]],
) -> dict[str, Any]:
    intent = _extract_trip_intent(prompt_text)
    fallback_distance = _round_trip_distance_km(intent)
    if not settings.GEMINI_API_KEY.strip():
        return _fallback_recommendation(available_vehicles, intent)
    distance, reasoning = _gemini_trip_estimate(
        intent,
        fallback_distance,
    )
    return _fallback_recommendation(
        available_vehicles,
        intent,
        distance_km=distance,
        reasoning=reasoning,
    )


def _parse_date_from_text(text: str) -> date | None:
    date_patterns = (
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%d.%m.%Y",
        "%d-%m-%y",
        "%d/%m/%y",
    )
    for raw_date in re.findall(r"\b\d{1,4}[./-]\d{1,2}[./-]\d{2,4}\b", text):
        for pattern in date_patterns:
            try:
                return datetime.strptime(raw_date, pattern).date()
            except ValueError:
                continue
    return None


def _extract_kyc_fields(cnic_text: str, license_text: str) -> dict[str, Any]:
    cnic_match = re.search(
        r"(?<!\d)(\d{5})[\s-]?(\d{7})[\s-]?(\d)(?!\d)",
        cnic_text,
    )
    name_match = re.search(
        r"(?:name|holder(?:'s)? name)\s*[:\-]\s*([A-Z][A-Z .'-]{2,80})",
        license_text,
        flags=re.IGNORECASE,
    )
    license_match = re.search(
        r"(?:license|licence)(?:\s*(?:no\.?|number))?\s*[:#\-]?\s*"
        r"([A-Z0-9][A-Z0-9/-]{3,31})",
        license_text,
        flags=re.IGNORECASE,
    )
    expiry_context = re.search(
        r"(?:expiry|expires?|valid\s+until)\D{0,16}"
        r"(\d{1,4}[./-]\d{1,2}[./-]\d{2,4})",
        license_text,
        flags=re.IGNORECASE,
    )
    license_expiry = (
        _parse_date_from_text(expiry_context.group(1))
        if expiry_context
        else _parse_date_from_text(license_text)
    )
    cnic_number = (
        f"{cnic_match.group(1)}-{cnic_match.group(2)}-{cnic_match.group(3)}"
        if cnic_match
        else None
    )
    full_name = " ".join(name_match.group(1).split()).strip(" .-") if name_match else None
    license_number = license_match.group(1).strip(" .-") if license_match else None
    is_valid = bool(
        full_name
        and cnic_number
        and license_number
        and license_expiry
        and license_expiry >= date.today()
    )
    return {
        "full_name": full_name,
        "cnic_number": cnic_number,
        "license_number": license_number,
        "license_expiry": license_expiry,
        "is_valid": is_valid,
    }


def extract_kyc_from_images(cnic_path: str, license_path: str) -> dict[str, Any]:
    tesseract_path = which("tesseract")
    if tesseract_path is None:
        raise RuntimeError(
            "Tesseract OCR was not found. Install Tesseract locally and add it to PATH."
        )
    pytesseract.pytesseract.tesseract_cmd = tesseract_path
    try:
        with Image.open(Path(cnic_path)) as cnic_image:
            cnic_text = pytesseract.image_to_string(cnic_image, lang="eng", config="--psm 6")
        with Image.open(Path(license_path)) as license_image:
            license_text = pytesseract.image_to_string(
                license_image,
                lang="eng",
                config="--psm 6",
            )
    except pytesseract.TesseractError as error:
        raise RuntimeError("Tesseract could not read the uploaded documents.") from error
    except OSError as error:
        raise ValueError("The uploaded image could not be read for OCR.") from error
    return _extract_kyc_fields(cnic_text, license_text)
