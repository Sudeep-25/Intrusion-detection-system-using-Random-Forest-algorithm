"""
myapp/views.py
==============
VIEW FUNCTIONS — the "brain" of each web page.

In Django's MVT pattern:
  Model    → database (models.py)
  View     → business logic (this file)
  Template → HTML rendering (templates/*.html)

Each view function:
  1. Receives an HTTP Request object (GET or POST).
  2. Does some processing (authenticate, collect data, call ML model, etc.).
  3. Returns an HTTP Response (renders an HTML template, or redirects).

DATA FLOW IN THIS APP
─────────────────────
Browser → [GET /] → index() → renders login form
         → [POST /] → index() → checks credentials → redirects to dashboard

Browser → [GET /dashboard] → dashboard() → reads dataset.csv → renders stats

Browser → [POST /dashboard] → dashboard() → redirects to home (step 1)

Browser → [POST /home] → home() → stores 12 features in session → redirect home_2
         → [POST /home_2] → home_2() → appends 12 more → redirect home_3
         → [POST /home_3] → home_3() → appends last 6 → feeds model → shows result

SESSION KEY: 'testing_data' — a Python list that accumulates all 30 feature
values across the 3 pages, then gets fed to the Random Forest model as one row.
"""

# ── Standard Library ──────────────────────────────────────────────────────────
import os

# ── Third-Party ───────────────────────────────────────────────────────────────
import joblib       # loads our saved RandomForest model (.h5 file)
import numpy as np  # converts Python list → numpy array for model.predict()
import pandas as pd # reads the dataset CSV for dashboard statistics

# ── Django ────────────────────────────────────────────────────────────────────
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods

# ── Our App ───────────────────────────────────────────────────────────────────
from .models import DetectionRecord, SystemLog


# ─────────────────────────────────────────────────────────────────────────────
# MODEL LOADING
# ─────────────────────────────────────────────────────────────────────────────
# We load the model ONCE when Django starts (module-level), NOT inside each
# view function.  Reloading 100 decision trees per HTTP request would be
# extremely slow.  Loaded once → cached in memory → instant predictions.
#
# BASE_DIR resolves the path relative to this file so it works regardless
# of which directory you run the server from.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'model.h5')

try:
    model = joblib.load(MODEL_PATH)
    print(f"[IDS] ✔ Random Forest model loaded from {MODEL_PATH}")
except FileNotFoundError:
    model = None
    print(f"[IDS] ✗ model.h5 not found at {MODEL_PATH}.")
    print("[IDS]   Run 'python train_model.py' first to train and save the model.")


# ─────────────────────────────────────────────────────────────────────────────
# FEATURE COLUMN ORDER
# ─────────────────────────────────────────────────────────────────────────────
# The model was trained with features in this exact order.
# When we collect user input we MUST supply them in the same order,
# otherwise predictions will be nonsense.
FEATURES = [
    # ── Page 1 (home.html) ──────────────────────────────────────────────────
    'duration',          # Length (seconds) of the connection
    'protocol_type',     # Protocol: 0=tcp, 1=udp, 2=icmp (encoded)
    'flag',              # Connection status flag (encoded integer)
    'src_bytes',         # Bytes sent from source to destination
    'dst_bytes',         # Bytes sent from destination to source
    'land',              # 1 if src/dst host&port are same, else 0
    'wrong_fragment',    # Number of wrong fragments
    'urgent',            # Number of urgent packets
    'hot',               # Number of "hot" indicators in content
    'num_failed_logins', # Number of failed login attempts
    'logged_in',         # 1 if successfully logged in, else 0
    'num_compromised',   # Number of compromised conditions

    # ── Page 2 (home_2.html) ────────────────────────────────────────────────
    'root_shell',        # 1 if root shell was obtained
    'su_attempted',      # 1 if su root command was attempted
    'num_file_creations',# Number of file-creation operations
    'num_shells',        # Number of shell prompts
    'num_access_files',  # Number of operations on access control files
    'is_guest_login',    # 1 if login is a guest login
    'count',             # Connections to the SAME host in the past 2 seconds
    'srv_count',         # Connections to the SAME service in the past 2 sec
    'serror_rate',       # % connections with SYN errors (same host, 2-sec window)
    'rerror_rate',       # % connections with REJ errors
    'same_srv_rate',     # % connections to the same service
    'diff_srv_rate',     # % connections to different services

    # ── Page 3 (home_3.html) ────────────────────────────────────────────────
    'srv_diff_host_rate',         # % connections to different hosts (same srv)
    'dst_host_count',             # Count of connections to same dst host (100-conn window)
    'dst_host_srv_count',         # Count of connections to same dst service
    'dst_host_diff_srv_rate',     # % connections to different services on dst host
    'dst_host_same_src_port_rate',# % connections using same src port to dst host
    'dst_host_srv_diff_host_rate',# % connections to different hosts for same service
]


# ─────────────────────────────────────────────────────────────────────────────
# HELPER: log a user action to the SystemLog table
# ─────────────────────────────────────────────────────────────────────────────
def _log(username, action, detail=''):
    """Write one row to the SystemLog table (silent — never crashes the app)."""
    try:
        SystemLog.objects.create(username=username, action=action, detail=detail)
    except Exception:
        pass  # DB may not be migrated yet; don't break the app


# ─────────────────────────────────────────────────────────────────────────────
# VIEW 1: index  →  /
# ─────────────────────────────────────────────────────────────────────────────
def index(request):
    """
    Login page.

    GET  → just show the login form (index.html)
    POST → validate username/password → redirect to dashboard OR show error

    Authentication is kept simple (hardcoded admin/admin) to match the original
    project.  In production you would use Django's built-in auth:
        from django.contrib.auth import authenticate, login
        user = authenticate(request, username=u, password=p)
    """
    if request.method == "POST":
        username = request.POST.get("loginusername", "").strip()
        password = request.POST.get("loginpassword", "").strip()

        # Validate credentials
        if username == "admin" and password == "admin":
            # Store the logged-in username in the session
            request.session['username'] = username
            _log(username, 'login')
            return redirect('dashboard')
        else:
            # Wrong credentials — pass an error message to the template.
            # context dict → accessible as {{ mymessage }} in the template.
            _log(username, 'login', 'Failed login attempt')
            return render(request, "index.html", {
                "mymessage": "Invalid credentials. Please try again.",
                "Flag": "True",
                "Navigate": "False",
            })

    # GET request → blank login form
    return render(request, "index.html")


# ─────────────────────────────────────────────────────────────────────────────
# VIEW 2: logout  →  /logout/
# ─────────────────────────────────────────────────────────────────────────────
def logout_view(request):
    """
    Clears the session and redirects to the login page.
    request.session.flush() removes ALL session data for this browser.
    """
    username = request.session.get('username', 'unknown')
    _log(username, 'logout')
    request.session.flush()
    return redirect('index')


# ─────────────────────────────────────────────────────────────────────────────
# VIEW 3: dashboard  →  /dashboard/
# ─────────────────────────────────────────────────────────────────────────────
def dashboard(request):
    """
    Shows dataset statistics and model performance.
    POST (clicking 'Start Detection') → redirects to the first input page.

    How we get the stats:
      - Load dataset.csv with pandas.
      - Count rows per Attack Type with value_counts().
      - Calculate model accuracy using stored attributes (from training output).
      - Pass everything as 'context' dict → available as {{ variable }} in HTML.
    """

    # Guard: must be logged in
    if 'username' not in request.session:
        return redirect('index')

    if request.method == "POST":
        # The "Start Detection" button submits a POST → go to step 1
        _log(request.session['username'], 'dashboard', 'Started detection')
        return redirect('home')

    # Load dataset for statistics
    dataset_path = os.path.join(BASE_DIR, 'dataset.csv')
    try:
        df = pd.read_csv(dataset_path)
        counts = df['Attack Type'].value_counts().to_dict()
        dos    = counts.get('dos',    0)
        normal = counts.get('normal', 0)
        probe  = counts.get('probe',  0)
        r2l    = counts.get('r2l',    0)
        u2r    = counts.get('u2r',    0)
        total  = len(df)
    except FileNotFoundError:
        dos = normal = probe = r2l = u2r = total = 0

    # Model performance scores from training
    # (Update these after running train_model.py)
    train_score = 0.99996
    test_score  = 0.98966

    _log(request.session['username'], 'dashboard', 'Dashboard viewed')

    context = {
        'dos':    dos,
        'normal': normal,
        'probe':  probe,
        'r2l':    r2l,
        'u2r':    u2r,
        'total':  total,
        'train_score': f"{train_score:.5f}",
        'test_score':  f"{test_score:.5f}",
        'username': request.session.get('username', ''),
    }

    return render(request, 'dashboard.html', context)


# ─────────────────────────────────────────────────────────────────────────────
# VIEW 4: home  →  /home   (Detection Step 1)
# ─────────────────────────────────────────────────────────────────────────────
def home(request):
    """
    Step 1 of the detection wizard — collects features 1–12.

    On POST:
      1. Extract 12 feature values from the form (request.POST.get).
      2. Put them into a Python list (testing_data).
      3. Save the list in request.session['testing_data'].
         → Django session = server-side storage linked to this browser's cookie.
         → This lets us accumulate data across multiple pages.
      4. Redirect to step 2 (home_2).

    On GET:
      Simply show the empty form.
    """
    if 'username' not in request.session:
        return redirect('index')

    if request.method == "POST":
        # Extract exactly the features for page 1 (in order!)
        page1_features = FEATURES[:12]  # first 12

        testing_data = []
        for feat in page1_features:
            value = request.POST.get(feat, '0')
            testing_data.append(float(value))   # cast to float for numpy

        # Store in session for subsequent pages to access
        request.session['testing_data'] = testing_data

        return redirect('home_2')

    return render(request, 'home.html', {'features': FEATURES[:12]})


# ─────────────────────────────────────────────────────────────────────────────
# VIEW 5: home_2  →  /home_2   (Detection Step 2)
# ─────────────────────────────────────────────────────────────────────────────
def home_2(request):
    """
    Step 2 — collects features 13–24.

    On POST:
      1. Retrieve the existing testing_data list from session.
      2. Append the next 12 feature values.
      3. Save back to session.
      4. Redirect to step 3.
    """
    if 'username' not in request.session:
        return redirect('index')

    if request.method == "POST":
        page2_features = FEATURES[12:24]   # middle 12

        testing_data = request.session.get('testing_data', [])

        for feat in page2_features:
            value = request.POST.get(feat, '0')
            testing_data.append(float(value))

        # IMPORTANT: re-assign to session so Django saves the changes
        request.session['testing_data'] = testing_data
        request.session.modified = True    # force session save

        return redirect('home_3')

    return render(request, 'home_2.html', {'features': FEATURES[12:24]})


# ─────────────────────────────────────────────────────────────────────────────
# VIEW 6: home_3  →  /home_3   (Detection Step 3 + PREDICTION)
# ─────────────────────────────────────────────────────────────────────────────
def home_3(request):
    """
    Step 3 — collects last 6 features, THEN runs the Random Forest prediction.

    On POST:
      1. Retrieve testing_data from session.
      2. Append final 6 features → now we have all 30.
      3. Convert to numpy array and reshape to (1, 30) — "one sample, 30 features".
      4. Call model.predict() → returns array like ['dos'].
      5. Save result to DetectionRecord database model.
      6. Pass prediction text to template via context dict.

    WHY arr.reshape(1, -1)?
      scikit-learn expects a 2-D input even for a single sample.
      Shape (30,) is 1-D.   Shape (1, 30) is 2-D (1 row, 30 columns). ✔
    """
    if 'username' not in request.session:
        return redirect('index')

    if request.method == "POST":
        page3_features = FEATURES[24:]    # last 6

        testing_data = request.session.get('testing_data', [])

        for feat in page3_features:
            value = request.POST.get(feat, '0')
            testing_data.append(float(value))

        request.session['testing_data'] = testing_data

        # ── Run prediction ────────────────────────────────────────────────────
        if model is None:
            pred_label = "ERROR: model not loaded"
        else:
            arr  = np.array(testing_data, dtype=float)   # Python list → numpy
            arr  = arr.reshape(1, -1)                     # (30,) → (1, 30)
            pred = model.predict(arr)                     # returns ['dos'] etc.
            pred_label = pred[0]                          # extract string

        # ── Save to database ──────────────────────────────────────────────────
        try:
            DetectionRecord.objects.create(
                attack_type=pred_label,
                status='normal' if pred_label == 'normal' else 'detected',
                raw_input=dict(zip(FEATURES, testing_data)),
            )
        except Exception:
            pass  # don't crash if DB not migrated yet

        _log(
            request.session.get('username', 'unknown'),
            'detect',
            f'Detected: {pred_label}'
        )

        # Clear session data for next detection run
        request.session.pop('testing_data', None)

        # Return same page with detection result (shown as SweetAlert popup)
        return render(request, 'home_3.html', {
            "mymessage": f"Detected Attack : {pred_label.upper()}",
            "Flag":      "True",
            "Navigate":  "False",
            "attack":    pred_label,
        })

    return render(request, 'home_3.html', {'features': FEATURES[24:]})


# ─────────────────────────────────────────────────────────────────────────────
# VIEW 7: history  →  /history/
# ─────────────────────────────────────────────────────────────────────────────
def history(request):
    """
    Shows the last 50 detection records from the database.
    Demonstrates Django ORM querying:
      DetectionRecord.objects.all()       → all rows
      .order_by('-timestamp')             → newest first
      [:50]                               → limit to 50
    """
    if 'username' not in request.session:
        return redirect('index')

    records = DetectionRecord.objects.all().order_by('-timestamp')[:50]
    return render(request, 'history.html', {'records': records})
