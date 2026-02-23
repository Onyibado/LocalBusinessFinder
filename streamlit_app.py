import streamlit as st
import requests

# No API key needed! Uses OpenStreetMap - 100% Free

CATEGORIES = {
    "Restaurant":    "restaurant",
    "Hospital":      "hospital",
    "Pharmacy":      "pharmacy",
    "Bank":          "bank",
    "Hotel":         "hotel",
    "Supermarket":   "supermarket",
    "Gym":           "fitness_centre",
    "School":        "school",
    "Gas Station":   "fuel",
    "Cafe":          "cafe",
    "Bar":           "bar",
    "Movie Theater": "cinema",
    "Park":          "park",
    "Shopping Mall": "mall",
}

st.set_page_config(page_title="Local Business Finder", page_icon="📍", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; background:#0F1923; color:#E8F4F8; }
.stApp { background:#0F1923; }
.header-box { background:linear-gradient(135deg,#1A2633,#0F1923); border-left:5px solid #00D4AA; border-radius:12px; padding:24px 28px; margin-bottom:24px; }
.header-box h1 { color:#00D4AA; font-size:2rem; margin:0; }
.header-box p  { color:#8BA5B8; margin:6px 0 0; }
.biz-card { background:#1E2D3D; border:1px solid #2A3F52; border-radius:14px; padding:18px 22px; margin-bottom:14px; }
.biz-name { font-size:1.1rem; font-weight:700; color:#E8F4F8; }
.biz-addr { color:#8BA5B8; font-size:0.88rem; margin-top:2px; }
.badge { display:inline-block; background:#00D4AA; color:#0F1923; border-radius:50%; width:30px; height:30px; line-height:30px; text-align:center; font-weight:700; font-size:0.85rem; margin-right:10px; }
.dir-link { display:inline-block; background:#FF6B35; color:white!important; padding:7px 16px; border-radius:8px; font-size:0.85rem; font-weight:600; text-decoration:none!important; margin-top:10px; margin-right:8px; }
.web-link { display:inline-block; background:#1A2633; border:1px solid #2A3F52; color:#8BA5B8!important; padding:7px 16px; border-radius:8px; font-size:0.85rem; font-weight:600; text-decoration:none!important; margin-top:10px; }
.loc-badge { background:#1A2633; border:1px solid #2A3F52; border-radius:10px; padding:10px 18px; margin-bottom:18px; color:#00C896; font-size:0.9rem; }
.stButton>button { background:#00D4AA; color:#0F1923; border:none; border-radius:8px; font-weight:700; padding:10px 28px; font-size:1rem; }
</style>
""", unsafe_allow_html=True)

# ── HELPERS ───────────────────────────────────
@st.cache_data(ttl=300)
def get_current_location():
    try:
        r = requests.get("http://ip-api.com/json/", timeout=6)
        d = r.json()
        if d.get("status") == "success":
            return d["lat"], d["lon"], f"{d['city']}, {d['country']}"
    except Exception:
        pass
    return None, None, None

@st.cache_data(ttl=300)
def geocode_city(city_name):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city_name, "format": "json", "limit": 1}
    headers = {"User-Agent": "LocalBusinessFinder/1.0"}
    r = requests.get(url, params=params, headers=headers, timeout=10)
    results = r.json()
    if results:
        name = results[0]["display_name"].split(",")[0] + ", " + results[0]["display_name"].split(",")[-1].strip()
        return float(results[0]["lat"]), float(results[0]["lon"]), name
    return None, None, None

@st.cache_data(ttl=120)
def fetch_places(lat, lon, category, radius):
    overpass_url = "https://overpass-api.de/api/interpreter"
    query = f"""
    [out:json][timeout:25];
    (
      node["amenity"="{category}"](around:{radius},{lat},{lon});
      way["amenity"="{category}"](around:{radius},{lat},{lon});
      node["shop"="{category}"](around:{radius},{lat},{lon});
      node["leisure"="{category}"](around:{radius},{lat},{lon});
      node["tourism"="{category}"](around:{radius},{lat},{lon});
    );
    out body center 20;
    """
    r = requests.post(overpass_url, data=query, timeout=30)
    if r.status_code != 200:
        raise Exception(f"Error {r.status_code}")
    elements = r.json().get("elements", [])
    places = []
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name")
        if not name:
            continue
        if el["type"] == "node":
            elat, elon = el.get("lat"), el.get("lon")
        else:
            center = el.get("center", {})
            elat, elon = center.get("lat"), center.get("lon")
        places.append({
            "name":    name,
            "address": (tags.get("addr:street","") + " " + tags.get("addr:city","")).strip(),
            "phone":   tags.get("phone",""),
            "website": tags.get("website",""),
            "lat":     elat,
            "lon":     elon,
        })
    return places

# ── HEADER ────────────────────────────────────
st.markdown("""
<div class="header-box">
  <h1>📍 Local Business Finder</h1>
  <p>Discover nearby businesses — powered by OpenStreetMap, completely free!</p>
</div>
""", unsafe_allow_html=True)

# ── SIDEBAR ───────────────────────────────────
with st.sidebar:
    st.markdown("### 📍 Location")
    location_mode = st.radio("Choose location method:",
                             ["🌐 Auto-Detect", "✏️ Type Manually"])

    manual_city = ""
    if location_mode == "✏️ Type Manually":
        manual_city = st.text_input("Enter city name:", placeholder="e.g. Abuja, Nigeria")

    st.markdown("---")
    st.markdown("### ⚙️ Search Settings")
    category = st.selectbox("Business Category", list(CATEGORIES.keys()))
    radius   = st.number_input("Search Radius (meters)", min_value=500,
                                max_value=50000, value=3000, step=500)
    search   = st.button("🔍 Search Now")
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown("Uses **OpenStreetMap** Overpass API — completely free, no API key needed!")

# ── LOCATION ──────────────────────────────────
lat = lon = loc_name = None

if location_mode == "✏️ Type Manually":
    if manual_city:
        with st.spinner(f"Looking up '{manual_city}'…"):
            try:
                lat, lon, loc_name = geocode_city(manual_city)
                if not lat:
                    st.error("City not found. Try typing it differently e.g. 'Lagos, Nigeria'")
            except Exception as e:
                st.error(f"Error finding city: {e}")
    else:
        st.info("👈 Type your city name in the sidebar to get started!")
else:
    lat, lon, loc_name = get_current_location()

if lat:
    st.markdown(f"""
    <div class="loc-badge">
      📡 Location set: <strong>{loc_name}</strong>
      &nbsp;|&nbsp; {lat:.4f}, {lon:.4f}
    </div>
    """, unsafe_allow_html=True)
elif location_mode == "🌐 Auto-Detect":
    st.warning("⚠️ Could not auto-detect your location. Try typing it manually in the sidebar.")

# ── SEARCH & RESULTS ──────────────────────────
if search:
    if not lat:
        st.error("Please set your location first!")
    else:
        cat_key = CATEGORIES[category]
        with st.spinner(f"Searching for '{category}' near {loc_name}…"):
            try:
                places = fetch_places(lat, lon, cat_key, radius)
            except Exception as e:
                st.error(f"Error: {e}")
                places = []

        if not places:
            st.info(f"No '{category}' found within {radius}m. Try increasing the radius.")
        else:
            st.success(f"✅ Found **{len(places)}** '{category}' near {loc_name}")
            st.markdown("---")
            for i, place in enumerate(places):
                name    = place.get("name", "Unknown")
                address = place.get("address", "").strip() or "Address not available"
                phone   = place.get("phone", "")
                website = place.get("website", "")
                dlat    = place.get("lat", lat)
                dlon    = place.get("lon", lon)
                dir_url = f"https://www.google.com/maps/dir/{lat},{lon}/{dlat},{dlon}"
                phone_html   = f'<div class="biz-addr">📞 {phone}</div>' if phone else ""
                website_html = f'<a class="web-link" href="{website}" target="_blank">🌐 Website</a>' if website else ""
                st.markdown(f"""
                <div class="biz-card">
                  <span class="badge">{i+1}</span>
                  <span class="biz-name">{name}</span>
                  <div class="biz-addr">📍 {address}</div>
                  {phone_html}
                  <a class="dir-link" href="{dir_url}" target="_blank">🗺 Get Directions</a>
                  {website_html}
                </div>
                """, unsafe_allow_html=True)
else:
    if lat:
        st.markdown("""
        <div style="text-align:center;padding:60px 0;color:#8BA5B8;">
          <div style="font-size:3rem">🗺️</div>
          <p style="font-size:1rem;margin-top:16px">
            Choose a category in the sidebar and click <strong>Search Now</strong>
          </p>
        </div>
        """, unsafe_allow_html=True)
