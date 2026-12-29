# TripGo | Ready-to-run travel companion demo

TripGo is a local-first student demonstration application with a responsive travel discovery interface, SQLite persistence, registration/login, sample destinations, hotel and guide booking records, trip planning and an illustrative emergency directory.

## Run on Windows
1. Install Python 3.10+ from https://www.python.org/downloads/ (enable **Add Python to PATH**).
2. Extract the ZIP folder.
3. Double-click `START_TRIPGO.bat`.
4. Open http://localhost:8000 if the browser does not open automatically.
5. Keep the terminal window open while using TripGo. Close it to stop the server.

No pip packages, MongoDB, API keys or cloud accounts are required. The SQLite database `tripgo.db` is created automatically and persists between runs.

## Demo accounts
- User: `demo@tripgo.test` / `Demo@1234`
- Admin: `admin@tripgo.test` / `Admin@1234`

New users can register from the login dialog. Passwords are stored as salted PBKDF2 hashes.

## Included features
- Responsive TripGo landing page and navigation
- Destination cards, categories and search
- Sample hotel listings and hotel booking records
- Local guide profiles and guide booking records
- Trip creation and saved trip list
- Starter travel checklist with custom items
- Illustrative emergency directory
- Admin overview counts
- Persistent local SQLite database

## Important limitations
This is a locally executable demonstration, not a live travel marketplace. Hotel, guide and transport prices/availability are sample data. Guide requests and hotel bookings are saved as demo records; no provider is notified and no real reservation is made. Emergency directory entries are illustrative and must be verified locally. Maps, live routing, live weather, payment processing, email verification and password reset are not connected. Destination photographs load from Unsplash and therefore require internet access; the rest of the core app runs locally.

## Troubleshooting
- If `python` is not recognized, reinstall Python and enable Add Python to PATH.
- If port 8000 is busy, close the other process or change `PORT` in the environment before starting.
- To reset demo data, stop the app and delete `tripgo.db`; it will be recreated on next launch.
