# from flask import Flask, request, jsonify
# import pandas as pd
# from prophet import Prophet

# app = Flask(__name__)

# data = pd.read_excel("gold_price_india_2015_2024.xlsx")
# data['Date'] = pd.to_datetime(data['Date'])

# df = data[['Date','GoldPrice_INR_per_10g']]
# df.columns = ['ds','y']

# model = Prophet(
#     changepoint_prior_scale=0.8,
#     yearly_seasonality=True,
#     seasonality_mode='multiplicative'
# )

# model.fit(df)

# future = model.make_future_dataframe(periods=240, freq='ME')
# forecast = model.predict(future)

# @app.route("/predict", methods=["POST"])
# def predict():

#     req = request.json
#     year = int(req["year"])
#     month = int(req["month"])

#     real = data[
#         (data['Date'].dt.year == year) &
#         (data['Date'].dt.month == month)
#     ]

#     if len(real) > 0:

#         price = real['GoldPrice_INR_per_10g'].values[0]

#         pred = forecast[
#             (forecast['ds'].dt.year == year) &
#             (forecast['ds'].dt.month == month)  ]

#         if len(pred) > 0:

#             price = float(pred['yhat'].values[0])

#             last_price = data['GoldPrice_INR_per_10g'].iloc[-1]

#             if price < last_price * 0.9:
#                 price = last_price * 1.02

#         else:
#             price = None

#     return jsonify({"price": price})

# @app.route("/")
# def home():
#     return """
#     <html>
#     <body>

#     <h2>Gold Price Predictor</h2>

#     <input id="month" placeholder="Month (1-12)">
#     <input id="year" placeholder="Year">

#     <button onclick="predict()">Predict</button>

#     <h3 id="result"></h3>

#     <script>

#     async function predict(){

#     let month = document.getElementById("month").value
#     let year = document.getElementById("year").value

#     let res = await fetch("/predict",{
#     method:"POST",
#     headers:{
#     "Content-Type":"application/json"
#     },
#     body:JSON.stringify({
#     month:month,
#     year:year
#     })
#     })

#     let data = await res.json()

#     document.getElementById("result").innerText =
#     "Gold Price: ₹ " + data.price + " per 10g"

#     }

#     </script>

#     </body>
#     </html>
#     """

# app.run()




from flask import Flask, request, jsonify, render_template
import pandas as pd
import random
from prophet import Prophet

app = Flask(__name__)

# ---------------- LOAD DATA ----------------
data = pd.read_excel("gold_price_india_2015_2024.xlsx")
data['Date'] = pd.to_datetime(data['Date'])

df = data[['Date', 'GoldPrice_INR_per_10g']]
df.columns = ['ds', 'y']

# ---------------- TRAIN MODEL ----------------
model = Prophet(
    changepoint_prior_scale=0.8,
    yearly_seasonality=True,
    seasonality_mode='multiplicative'
)

model.fit(df)

future = model.make_future_dataframe(periods=240, freq='ME')
forecast = model.predict(future)

alerts = []

# ---------------- HOME ----------------
@app.route("/")
def home():
    last_price = float(data['GoldPrice_INR_per_10g'].iloc[-1])
    return render_template("index.html", live_price=last_price)

# ---------------- PREDICT ----------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        req = request.json

        year = int(req.get("year"))
        month = int(req.get("month"))

        pred = forecast[
            (forecast['ds'].dt.year == year) &
            (forecast['ds'].dt.month == month)
        ]

        if len(pred) == 0:
            return jsonify({"error": "No prediction available"})

        price = float(pred['yhat'].values[0])

        return jsonify({"price": round(price, 2)})

    except Exception as e:
        return jsonify({"error": str(e)})

# ---------------- LIVE PRICE ----------------
@app.route("/live-price")
def live_price():
    base_price = float(data['GoldPrice_INR_per_10g'].iloc[-1])
    price = base_price + random.uniform(-200, 200)

    triggered = []

    global alerts
    remaining_alerts = []

    for a in alerts:
        if price >= a:
            triggered.append(a)
        else:
            remaining_alerts.append(a)

    alerts = remaining_alerts   # 🔥 remove triggered alerts

    return jsonify({
        "price": price,
        "alerts": triggered
    })

# ---------------- SET ALERT ----------------
@app.route("/set-alert", methods=["POST"])
def set_alert():
    try:
        price = float(request.form.get("price"))
        alerts.append(price)
        return jsonify({"message": "Alert set successfully!"})
    except:
        return jsonify({"message": "Error setting alert"})

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)




# from flask import Flask, request, jsonify, render_template
# import pandas as pd
# from prophet import Prophet
# import random

# app = Flask(__name__)

# # ---------------- DATA ----------------
# data = pd.read_excel("gold_price_india_2015_2024.xlsx")
# data['Date'] = pd.to_datetime(data['Date'])

# df = data[['Date', 'GoldPrice_INR_per_10g']]
# df.columns = ['ds', 'y']

# # ---------------- MODEL ----------------
# model = Prophet(
#     changepoint_prior_scale=0.8,
#     yearly_seasonality=True,
#     seasonality_mode='multiplicative'
# )

# model.fit(df)

# future = model.make_future_dataframe(periods=240, freq='ME')
# forecast = model.predict(future)

# alerts = []

# # ---------------- PAGES ----------------
# @app.route("/")
# def home():
#     return render_template("index.html")

# @app.route("/dashboard")
# def dashboard():
#     last_price = float(data['GoldPrice_INR_per_10g'].iloc[-1])
#     return render_template("dashboard.html", live_price=last_price)

# @app.route("/predict-page")
# def predict_page():
#     return render_template("predict.html")

# @app.route("/about")
# def about():
#     return render_template("about.html")

# # ---------------- PREDICT ----------------
# @app.route("/predict", methods=["POST"])
# def predict():
#     try:
#         req = request.json
#         year = int(req.get("year"))
#         month = int(req.get("month"))

#         pred = forecast[
#             (forecast['ds'].dt.year == year) &
#             (forecast['ds'].dt.month == month)
#         ]

#         if len(pred) == 0:
#             return jsonify({"error": "No prediction available"})

#         price = float(pred['yhat'].values[0])
#         return jsonify({"price": round(price, 2)})

#     except Exception as e:
#         return jsonify({"error": str(e)})

# # ---------------- LIVE PRICE ----------------
# @app.route("/live-price")
# def live_price():
#     base_price = float(data['GoldPrice_INR_per_10g'].iloc[-1])

#     # 🔥 thoda variation for graph
#     price = base_price + random.uniform(-200, 200)

#     triggered = []

#     global alerts
#     remaining_alerts = []

#     for a in alerts:
#         if price >= a:
#             triggered.append(a)
#         else:
#             remaining_alerts.append(a)

#     alerts = remaining_alerts

#     return jsonify({
#         "price": round(price, 2),
#         "alerts": triggered
#     })

# # ---------------- ALERT ----------------
# @app.route("/set-alert", methods=["POST"])
# def set_alert():
#     try:
#         price = float(request.form.get("price"))
#         alerts.append(price)
#         return jsonify({"message": "Alert set successfully!"})
#     except:
#         return jsonify({"message": "Error setting alert"})

# # ---------------- RUN ----------------
# if __name__ == "__main__":
#     app.run(debug=True)