# Beginner guide
- frontend/ is what you see: index (home), login, dashboard, demo. site.css styles the home pages; theme.js handles light/dark.
- backend/main.py is the server and API. analysis.py does the maths. fetch_real_data.py downloads NASA data.
- data/ holds the downloaded readings and the accounts database.

## Questions a review panel may ask
- LST or air temperature? Land surface temperature, from MODIS.
- How is priority scored? 60% heat, 40% low NDVI. These weights are our choice.
- Is NDVI tree canopy? No, it is greenness.
- Is the simulator accurate? It is an estimate based on adjustable assumptions.
- How are passwords stored? Salted PBKDF2 hashes.
