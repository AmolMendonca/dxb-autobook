"""Constants and configuration for DXB flight discovery."""

# GCC country IATA airport codes (UAE, Saudi, Bahrain, Kuwait, Oman, Qatar)
GCC_AIRPORT_CODES = {
    # UAE
    "DXB", "AUH", "SHJ", "RKT", "AAN", "FJR", "DWC",
    # Saudi Arabia
    "RUH", "JED", "DMM", "MED", "AHB", "TIF", "GIZ", "TUU", "ELQ", "AJF",
    "HOF", "ABT", "RAH", "RAE", "URY", "WAE", "SHW", "DWD", "EAM", "BHH",
    "YNB", "HAS", "NEJ",
    # Bahrain
    "BAH",
    # Kuwait
    "KWI",
    # Oman
    "MCT", "SLL", "DQM", "KHS", "MSH", "SHH",
    # Qatar
    "DOH", "DIA",
}

# GCC city names for fuzzy matching (lowercase)
GCC_CITY_NAMES = {
    # UAE
    "dubai", "abu dhabi", "sharjah", "ajman", "ras al khaimah", "fujairah",
    "al ain",
    # Saudi Arabia
    "riyadh", "jeddah", "dammam", "medina", "madinah", "mecca", "makkah",
    "abha", "tabuk", "taif", "jazan", "jizan", "buraidah", "hail", "ha'il",
    "najran", "yanbu", "al baha", "arar", "sakaka", "hofuf",
    # Bahrain
    "bahrain", "manama",
    # Kuwait
    "kuwait", "kuwait city",
    # Oman
    "muscat", "salalah", "duqm", "khasab", "sohar",
    # Qatar
    "doha", "qatar",
}

# DXB airport flight information URL
DXB_FLIGHTS_URL = "https://www.dubaiairports.ae/flight-information"

# Departure time window in hours
DEPARTURE_WINDOW_HOURS = 48

# Proxy country codes
PROXY_UAE = "ae"
PROXY_US = "us"

# Airline website URLs for booking
AIRLINE_URLS = {
    "Emirates": "https://www.emirates.com",
    "flydubai": "https://www.flydubai.com",
    "Turkish Airlines": "https://www.turkishairlines.com",
    "Lufthansa": "https://www.lufthansa.com",
    "British Airways": "https://www.britishairways.com",
    "Air France": "https://www.airfrance.com",
    "KLM": "https://www.klm.com",
    "Qatar Airways": "https://www.qatarairways.com",
    "Etihad Airways": "https://www.etihad.com",
    "Singapore Airlines": "https://www.singaporeair.com",
    "Cathay Pacific": "https://www.cathaypacific.com",
    "Air India": "https://www.airindia.com",
    "IndiGo": "https://www.goindigo.in",
    "SpiceJet": "https://www.spicejet.com",
    "SriLankan Airlines": "https://www.srilankan.com",
    "Pakistan International Airlines": "https://www.piac.com.pk",
    "Ethiopian Airlines": "https://www.ethiopianairlines.com",
    "Kenya Airways": "https://www.kenya-airways.com",
    "EgyptAir": "https://www.egyptair.com",
    "Royal Jordanian": "https://www.rj.com",
    "Gulf Air": "https://www.gulfair.com",
    "Oman Air": "https://www.omanair.com",
    "Wizz Air Abu Dhabi": "https://wizzair.com",
    "Air Arabia": "https://www.airarabia.com",
    "Jazeera Airways": "https://www.jazeeraairways.com",
    "LOT Polish Airlines": "https://www.lot.com",
    "Swiss": "https://www.swiss.com",
    "Austrian Airlines": "https://www.austrian.com",
    "ITA Airways": "https://www.ita-airways.com",
    "Aeroflot": "https://www.aeroflot.ru",
    "Thai Airways": "https://www.thaiairways.com",
    "Malaysia Airlines": "https://www.malaysiaairlines.com",
    "Qantas": "https://www.qantas.com",
    "Japan Airlines": "https://www.jal.co.jp",
    "Korean Air": "https://www.koreanair.com",
    "China Southern": "https://www.csair.com",
    "China Eastern": "https://www.ceair.com",
    "Garuda Indonesia": "https://www.garuda-indonesia.com",
    "Vietnam Airlines": "https://www.vietnamairlines.com",
    "Philippine Airlines": "https://www.philippineairlines.com",
    "South African Airways": "https://www.flysaa.com",
    "LATAM": "https://www.latam.com",
    "United Airlines": "https://www.united.com",
    "American Airlines": "https://www.aa.com",
    "Delta Air Lines": "https://www.delta.com",
}

# Google Flights fallback URL
GOOGLE_FLIGHTS_URL = "https://www.google.com/travel/flights"
