# Firebase setup (Google sign-in)

Free on the Spark plan, no card needed.

## 1. Firebase project
1. https://console.firebase.google.com -> **Add project**.
2. **Build -> Authentication -> Get started -> Sign-in method -> Google -> Enable**. Save.
3. **Project settings (gear) -> General -> Web API Key**. Copy it into `.env`:
   `FIREBASE_WEB_API_KEY=...`
   (If no key is shown, add a Web app under "Your apps" first.)

## 2. OAuth client for the desktop app
1. Open https://console.cloud.google.com and select **the same project** (Firebase created it).
2. **APIs & Services -> OAuth consent screen**: fill in the app name and your email.
   While the app is in "Testing", add your teammates' Gmail addresses under **Test users**
   (or publish the app).
3. **APIs & Services -> Credentials -> Create credentials -> OAuth client ID ->
   Application type: Desktop app**. Create, then **Download JSON**.
4. Save the file as `credentials/google_oauth_client.json`.

## 3. Allow that client in Firebase
Firebase console -> **Authentication -> Sign-in method -> Google -> edit ->
"Safelist client IDs from external projects"** -> paste the Desktop client ID
(ends with `.apps.googleusercontent.com`) -> Save.

Skip this only if sign-in already works; it is needed when Firebase answers
`INVALID_IDP_RESPONSE` / "audience is not authorized".

## 4. Finish
In `.env`:

```
FIREBASE_WEB_API_KEY=your-key
GOOGLE_OAUTH_CLIENT_PATH=credentials/google_oauth_client.json
ALLOWED_EMAIL_DOMAIN=            # leave empty so anyone in the city can sign in; set a domain to restrict
AUTH_DEV_MODE=false              # hide the developer sign-in for the demo
```

## How the login works
1. `auth/google_oauth.py` opens the browser; the user picks a Google account.
   Google sends an ID token back to a temporary `localhost` port.
2. `auth/firebase_auth.py` posts that token to Firebase (`accounts:signInWithIdp`).
   Firebase returns the user id, name, email, photo and a refresh token.
3. `services/auth_service.py` checks the email domain, saves the user in MySQL and
   stores the session in `~/.findit/session.json`, so the next launch skips the login.
