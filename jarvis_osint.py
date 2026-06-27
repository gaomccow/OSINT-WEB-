#!/usr/bin/env python3
import os
import re
import json
import webbrowser

# Optional external dependencies for specific tasks (Fail gracefully if missing)
try:
    from PIL import Image, ExifTags
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# ==========================================
# CONFIGURATION & API KEYS
# ==========================================
GOOGLE_VISION_API_KEY = os.environ.get("GOOGLE_VISION_API_KEY", "YOUR_GOOGLE_VISION_KEY")
CLARIFAI_API_KEY = os.environ.get("CLARIFAI_API_KEY", "YOUR_CLARIFAI_KEY")

# ==========================================
# MODULE 1: GOOGLE DORKING ENGINE
# ==========================================
class DorkEngine:
    @staticmethod
    def generate(target_entity, platform="general"):
        dorks = []
        if platform == "linkedin":
            dorks.append(f'site:linkedin.com/in "{target_entity}"')
        elif platform == "twitter":
            dorks.append(f'site:twitter.com "{target_entity}"')
        elif platform == "documents":
            dorks.append(f'"{target_entity}" ext:pdf OR ext:doc OR ext:xlsx OR ext:txt')
        else:
            dorks.append(f'"{target_entity}" intitle:"index of"')
            dorks.append(f'"{target_entity}" inurl:admin')

        print(f"\n[+] Generated Dorks for '{target_entity}' ({platform}):")
        for d in dorks:
            print(f"    -> {d}")
        return dorks

# ==========================================
# MODULE 2: IMAGE ANALYSIS & EXIF
# ==========================================
class ImageAnalyzer:
    @staticmethod
    def extract_exif(image_path):
        if not HAS_PIL:
            print("[-] Pillow library required. Run: pip install Pillow")
            return None

        try:
            img = Image.open(image_path)
            exif_data = img._getexif()
            if not exif_data:
                print("[-] No EXIF data found.")
                return None

            clean_exif = {}
            for tag_id, value in exif_data.items():
                tag_name = ExifTags.TAGS.get(tag_id, tag_id)
                clean_exif[tag_name] = value

            print(f"\n[+] EXIF Data Extracted for {image_path}:")
            if 'GPSInfo' in clean_exif:
                print(f"    -> GPS Data found: {clean_exif['GPSInfo']}")
            else:
                print("    -> No GPS coordinates found.")
            return clean_exif
        except Exception as e:
            print(f"[-] Error analyzing image: {e}")
            return None

# ==========================================
# MODULE 3: GEOSPATIAL MAPPING (LEAFLET.JS)
# ==========================================
class GeoMapper:
    @staticmethod
    def generate_map(coords_list, output_file="osint_map.html"):
        html_template = f'''<!DOCTYPE html>
<html>
<head>
    <title>Jarvis OSINT Geo-Map</title>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style> #map {{ height: 100vh; width: 100%; margin: 0; padding: 0; }} body {{ margin: 0; }} </style>
</head>
<body>
    <div id="map"></div>
    <script>
        var map = L.map('map').setView([0, 0], 2);
        L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
            maxZoom: 19, attribution: '© OpenStreetMap'
        }}).addTo(map);

        var markers = {json.dumps(coords_list)};
        if(markers.length > 0) {{
            map.setView([markers[0].lat, markers[0].lng], 10);
            markers.forEach(function(m) {{
                L.marker([m.lat, m.lng]).addTo(map)
                    .bindPopup('<b>' + m.title + '</b><br>' + m.desc);
            }});
        }}
    </script>
</body>
</html>'''
        try:
            with open(output_file, "w") as f:
                f.write(html_template)

            full_path = "file://" + os.path.realpath(output_file)
            print(f"\n[+] Map generated successfully.")
            webbrowser.open(full_path)
        except Exception as e:
            print(f"[-] Failed to generate map: {e}")

# ==========================================
# MODULE 4: THE "JARVIS" AGENT ROUTER
# ==========================================
class JarvisAgent:
    def __init__(self):
        print("========================================")
        print(" Jarvis OSINT Protocol Activated")
        print("========================================")
        print("Available modules: Dorking, Exif Analysis, Mapping.")
        print("Type 'exit' to shutdown.\n")

    def parse_intent(self, command):
        command = command.lower().strip()

        if "dork" in command or "find files" in command:
            match = re.search(r'"([^"]+)"', command)
            target = match.group(1) if match else input("Target entity (name/domain): ")
            platform = "general"
            if "linkedin" in command: platform = "linkedin"
            elif "document" in command or "pdf" in command: platform = "documents"
            DorkEngine.generate(target, platform)

        elif "image" in command or "exif" in command or "analyze photo" in command:
            match = re.search(r'"([^"]+)"', command)
            path = match.group(1) if match else input("Path to image file: ")
            ImageAnalyzer.extract_exif(path)

        elif "map" in command or "locate" in command:
            print("[*] Generating geospatial visualization...")
            sample_coords = [
                {"lat": 51.505, "lng": -0.09, "title": "Target Location 1", "desc": "Sourced via EXIF"},
                {"lat": 51.51, "lng": -0.1, "title": "Target Location 2", "desc": "Sourced via IP Geo"}
            ]
            GeoMapper.generate_map(sample_coords)

        elif command == 'exit':
            print("[*] Shutting down.")
            exit(0)
        else:
            print("[-] Intent not recognized. Try keywords like 'dork', 'analyze image', or 'map'.")

    def listen(self):
        while True:
            try:
                user_input = input("\n[Investigator] > ")
                if user_input:
                    self.parse_intent(user_input)
            except (KeyboardInterrupt, EOFError):
                print("\n[*] Shutting down.")
                break

if __name__ == "__main__":
    jarvis = JarvisAgent()
    jarvis.listen()
