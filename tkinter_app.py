import tkinter as tk
from tkinter import ttk, messagebox, font
import requests
import webbrowser
import threading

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

COLORS = {
    "bg":      "#0F1923",
    "panel":   "#1A2633",
    "card":    "#1E2D3D",
    "accent":  "#00D4AA",
    "accent2": "#FF6B35",
    "text":    "#E8F4F8",
    "subtext": "#8BA5B8",
    "border":  "#2A3F52",
    "star":    "#FFD700",
    "green":   "#00C896",
}

def get_current_location():
    try:
        r = requests.get("http://ip-api.com/json/", timeout=6)
        d = r.json()
        if d.get("status") == "success":
            return d["lat"], d["lon"], f"{d['city']}, {d['country']}"
    except Exception:
        pass
    return None, None, None

def geocode_city(city_name):
    """Convert city name to lat/lon using Nominatim (OpenStreetMap)"""
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city_name, "format": "json", "limit": 1}
    headers = {"User-Agent": "LocalBusinessFinder/1.0"}
    r = requests.get(url, params=params, headers=headers, timeout=10)
    results = r.json()
    if results:
        return float(results[0]["lat"]), float(results[0]["lon"]), results[0]["display_name"].split(",")[0] + ", " + results[0]["display_name"].split(",")[-1].strip()
    return None, None, None

def fetch_places(lat, lon, category, radius=3000):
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
        raise Exception(f"Error {r.status_code}: Could not fetch places")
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
            "address": (tags.get("addr:street", "") + " " + tags.get("addr:city", "")).strip(),
            "phone":   tags.get("phone", ""),
            "website": tags.get("website", ""),
            "lat":     elat,
            "lon":     elon,
        })
    return places

def directions_url(lat, lon, dlat, dlon):
    return f"https://www.google.com/maps/dir/{lat},{lon}/{dlat},{dlon}"

class LocalBusinessFinder(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Local Business Finder")
        self.geometry("980x750")
        self.minsize(800, 600)
        self.configure(bg=COLORS["bg"])
        self.resizable(True, True)
        self.lat = self.lon = None
        self.location_name = ""
        self._build_fonts()
        self._build_ui()
        self._auto_detect_location()

    def _build_fonts(self):
        self.f_title = font.Font(family="Segoe UI", size=22, weight="bold")
        self.f_body  = font.Font(family="Segoe UI", size=10)
        self.f_small = font.Font(family="Segoe UI", size=9)
        self.f_btn   = font.Font(family="Segoe UI", size=10, weight="bold")
        self.f_card  = font.Font(family="Segoe UI", size=11, weight="bold")

    def _build_ui(self):
        # ── Header
        header = tk.Frame(self, bg=COLORS["panel"], pady=16)
        header.pack(fill="x")
        tk.Label(header, text="📍 Local Business Finder",
                 font=self.f_title, bg=COLORS["panel"],
                 fg=COLORS["accent"]).pack(side="left", padx=24)
        self.loc_label = tk.Label(header, text="Detecting location...",
                                  font=self.f_small, bg=COLORS["panel"],
                                  fg=COLORS["subtext"])
        self.loc_label.pack(side="left", padx=10)

        # ── Location row (manual entry)
        loc_frame = tk.Frame(self, bg=COLORS["bg"], pady=10, padx=20)
        loc_frame.pack(fill="x")

        tk.Label(loc_frame, text="📍 Location:", font=self.f_body,
                 bg=COLORS["bg"], fg=COLORS["text"]).pack(side="left", padx=(0, 6))

        self.city_var = tk.StringVar()
        self.city_entry = tk.Entry(loc_frame, textvariable=self.city_var,
                                   width=30, font=self.f_body,
                                   bg=COLORS["card"], fg=COLORS["text"],
                                   insertbackground=COLORS["accent"],
                                   relief="flat", bd=4)
        self.city_entry.pack(side="left", padx=4)
        self.city_entry.insert(0, "e.g. Abuja, Nigeria")
        self.city_entry.bind("<FocusIn>", self._clear_placeholder)
        self.city_entry.bind("<FocusOut>", self._restore_placeholder)

        tk.Button(loc_frame, text="🔎 Set Location",
                  font=self.f_small, bg=COLORS["accent"],
                  fg="#0F1923", relief="flat", padx=10, pady=4,
                  cursor="hand2",
                  command=self._manual_location).pack(side="left", padx=8)

        tk.Button(loc_frame, text="📡 Auto-Detect",
                  font=self.f_small, bg=COLORS["panel"],
                  fg=COLORS["subtext"], relief="flat", padx=10, pady=4,
                  cursor="hand2",
                  command=self._auto_detect_location).pack(side="left", padx=4)

        # ── Search bar
        sf = tk.Frame(self, bg=COLORS["bg"], pady=10, padx=20)
        sf.pack(fill="x")
        tk.Label(sf, text="Category:", font=self.f_body,
                 bg=COLORS["bg"], fg=COLORS["text"]).pack(side="left", padx=(0, 6))
        self.cat_var = tk.StringVar(value="Restaurant")
        ttk.Combobox(sf, textvariable=self.cat_var,
                     values=list(CATEGORIES.keys()),
                     state="readonly", width=18,
                     font=self.f_body).pack(side="left", padx=4)
        tk.Label(sf, text="Radius (m):", font=self.f_body,
                 bg=COLORS["bg"], fg=COLORS["text"]).pack(side="left", padx=(14, 6))
        self.radius_var = tk.StringVar(value="3000")
        tk.Entry(sf, textvariable=self.radius_var, width=7, font=self.f_body,
                 bg=COLORS["card"], fg=COLORS["text"],
                 insertbackground=COLORS["accent"],
                 relief="flat", bd=4).pack(side="left", padx=4)
        self.search_btn = tk.Button(sf, text="🔍  Search",
                                    font=self.f_btn, bg=COLORS["accent"],
                                    fg="#0F1923", relief="flat",
                                    padx=18, pady=6, cursor="hand2",
                                    command=self._search)
        self.search_btn.pack(side="left", padx=14)

        # ── Status
        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")
        self.status_var = tk.StringVar(value="Detecting your location…")
        tk.Label(self, textvariable=self.status_var, font=self.f_small,
                 bg=COLORS["panel"], fg=COLORS["subtext"],
                 anchor="w", padx=20, pady=4).pack(fill="x")

        # ── Results canvas
        outer = tk.Frame(self, bg=COLORS["bg"])
        outer.pack(fill="both", expand=True, padx=16, pady=10)
        self.canvas = tk.Canvas(outer, bg=COLORS["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(outer, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.rf = tk.Frame(self.canvas, bg=COLORS["bg"])
        self.cw = self.canvas.create_window((0, 0), window=self.rf, anchor="nw")
        self.rf.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(
            self.cw, width=e.width))
        self.canvas.bind_all("<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self._placeholder()

    def _clear_placeholder(self, e):
        if self.city_var.get() == "e.g. Abuja, Nigeria":
            self.city_entry.delete(0, "end")
            self.city_entry.config(fg=COLORS["text"])

    def _restore_placeholder(self, e):
        if not self.city_var.get():
            self.city_entry.insert(0, "e.g. Abuja, Nigeria")
            self.city_entry.config(fg=COLORS["subtext"])

    def _placeholder(self):
        for w in self.rf.winfo_children():
            w.destroy()
        tk.Label(self.rf,
                 text="🗺️\n\nSet your location above, select a category\nand press Search to discover nearby businesses",
                 font=self.f_body, bg=COLORS["bg"],
                 fg=COLORS["subtext"], justify="center").pack(pady=80)

    def _manual_location(self):
        city = self.city_var.get().strip()
        if not city or city == "e.g. Abuja, Nigeria":
            messagebox.showwarning("No Location", "Please type a city name first!")
            return
        self.status_var.set(f"🔍 Looking up '{city}'…")
        self.loc_label.config(text="Searching…", fg=COLORS["subtext"])
        threading.Thread(target=self._geocode_thread, args=(city,), daemon=True).start()

    def _geocode_thread(self, city):
        try:
            lat, lon, name = geocode_city(city)
            self.after(0, self._on_location, lat, lon, name)
        except Exception:
            self.after(0, self._on_location, None, None, None)

    def _auto_detect_location(self):
        self.status_var.set("📡 Detecting your location…")
        self.loc_label.config(text="Detecting…", fg=COLORS["subtext"])
        threading.Thread(target=self._detect_thread, daemon=True).start()

    def _detect_thread(self):
        lat, lon, name = get_current_location()
        self.after(0, self._on_location, lat, lon, name)

    def _on_location(self, lat, lon, name):
        if lat:
            self.lat, self.lon, self.location_name = lat, lon, name
            self.loc_label.config(
                text=f"📍 {name}  ({lat:.4f}, {lon:.4f})", fg=COLORS["green"])
            self.status_var.set(f"Location set: {name}. Choose a category and search!")
        else:
            self.loc_label.config(text="⚠️ Could not detect location", fg=COLORS["accent2"])
            self.status_var.set("Could not find location. Try typing another city name.")

    def _search(self):
        if not self.lat:
            messagebox.showwarning("No Location",
                "Please set your location first!")
            return
        try:
            radius = int(self.radius_var.get())
        except ValueError:
            messagebox.showwarning("Invalid Radius", "Please enter a number for radius.")
            return
        cat_name = self.cat_var.get()
        cat_key  = CATEGORIES[cat_name]
        self.status_var.set(f"🔍 Searching for '{cat_name}' near {self.location_name}…")
        self.search_btn.config(state="disabled")
        threading.Thread(target=self._search_thread,
                         args=(cat_name, cat_key, radius), daemon=True).start()

    def _search_thread(self, cat_name, cat_key, radius):
        try:
            places = fetch_places(self.lat, self.lon, cat_key, radius)
            self.after(0, self._show_results, places, cat_name)
        except Exception as ex:
            self.after(0, self._search_error, str(ex))

    def _search_error(self, msg):
        self.search_btn.config(state="normal")
        self.status_var.set("❌ Error during search.")
        messagebox.showerror("Search Error", msg)

    def _show_results(self, places, category):
        self.search_btn.config(state="normal")
        for w in self.rf.winfo_children():
            w.destroy()
        if not places:
            self.status_var.set(f"No '{category}' found within the specified radius.")
            tk.Label(self.rf,
                     text=f"😕  No '{category}' found nearby.\nTry increasing the radius.",
                     font=self.f_body, bg=COLORS["bg"],
                     fg=COLORS["subtext"], justify="center").pack(pady=80)
            return
        self.status_var.set(f"✅ Found {len(places)} '{category}' near {self.location_name}")
        for i, place in enumerate(places):
            self._build_card(place, i)

    def _build_card(self, place, index):
        card = tk.Frame(self.rf, bg=COLORS["card"], pady=12, padx=14)
        card.pack(fill="x", padx=6, pady=5)
        tk.Label(card, text=str(index + 1), font=self.f_card,
                 bg=COLORS["accent"], fg="#0F1923",
                 width=3, pady=4).pack(side="left", padx=(0, 12))
        info = tk.Frame(card, bg=COLORS["card"])
        info.pack(side="left", fill="both", expand=True)
        tk.Label(info, text=place.get("name", "Unknown"),
                 font=self.f_card, bg=COLORS["card"],
                 fg=COLORS["text"], anchor="w").pack(fill="x")
        address = place.get("address", "").strip() or "Address not available"
        tk.Label(info, text=f"📍 {address}", font=self.f_small,
                 bg=COLORS["card"], fg=COLORS["subtext"], anchor="w").pack(fill="x")
        phone = place.get("phone", "")
        if phone:
            tk.Label(info, text=f"📞 {phone}", font=self.f_small,
                     bg=COLORS["card"], fg=COLORS["subtext"], anchor="w").pack(fill="x")
        btns = tk.Frame(card, bg=COLORS["card"])
        btns.pack(side="right", padx=(12, 0))
        dlat    = place.get("lat", self.lat)
        dlon    = place.get("lon", self.lon)
        dir_url = directions_url(self.lat, self.lon, dlat, dlon)
        tk.Button(btns, text="🗺 Directions", font=self.f_small,
                  bg=COLORS["accent2"], fg="white", relief="flat",
                  padx=10, pady=5, cursor="hand2",
                  command=lambda u=dir_url: webbrowser.open(u)).pack(pady=2)
        website = place.get("website", "")
        if website:
            tk.Button(btns, text="🌐 Website", font=self.f_small,
                      bg=COLORS["panel"], fg=COLORS["subtext"], relief="flat",
                      padx=10, pady=5, cursor="hand2",
                      command=lambda u=website: webbrowser.open(u)).pack(pady=2)

if __name__ == "__main__":
    app = LocalBusinessFinder()
    app.mainloop()
