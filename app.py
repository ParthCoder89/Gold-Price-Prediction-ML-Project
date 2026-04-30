# from flask import Flask, request, jsonify, render_template
# import pandas as pd
# import random
# from prophet import Prophet

# app = Flask(__name__)

# # ---------------- LOAD DATA ----------------
# data = pd.read_excel("gold_price_india_2015_2024.xlsx")
# data['Date'] = pd.to_datetime(data['Date'])

# df = data[['Date', 'GoldPrice_INR_per_10g']]
# df.columns = ['ds', 'y']

# # ---------------- TRAIN MODEL ----------------
# model = Prophet(
#     changepoint_prior_scale=0.8,
#     yearly_seasonality=True,
#     seasonality_mode='multiplicative'
# )

# model.fit(df)

# future = model.make_future_dataframe(periods=240, freq='ME')
# forecast = model.predict(future)

# alerts = []

# # ---------------- HOME ----------------
# @app.route("/")
# def home():
#     last_price = float(data['GoldPrice_INR_per_10g'].iloc[-1])
#     return render_template("index.html", live_price=last_price)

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
#     price = base_price + random.uniform(-200, 200)

#     triggered = []

#     global alerts
#     remaining_alerts = []

#     for a in alerts:
#         if price >= a:
#             triggered.append(a)
#         else:
#             remaining_alerts.append(a)

#     alerts = remaining_alerts   # 🔥 remove triggered alerts

#     return jsonify({
#         "price": price,
#         "alerts": triggered
#     })

# # ---------------- SET ALERT ----------------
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



from flask import Flask, request, jsonify, render_template
import pandas as pd
import random
from prophet import Prophet
from datetime import datetime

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
    return render_template("index.html", live_price=round(last_price, 2))


# ---------------- PREDICT ----------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        req = request.json

        year = int(req.get("year"))
        month = int(req.get("month"))

        # 🔍 Find prediction
        pred = forecast[
            (forecast['ds'].dt.year == year) &
            (forecast['ds'].dt.month == month)
        ]

        if len(pred) == 0:
            return jsonify({"error": "No prediction available"})

        predicted_price = float(pred['yhat'].values[0])

        # 🔥 Current price
        current_price = float(data['GoldPrice_INR_per_10g'].iloc[-1])

        # 🔥 Difference
        difference = predicted_price - current_price

        # 🔥 Days difference
        today = datetime.today()
        target_date = datetime(year, month, 1)
        days_diff = (target_date - today).days

        return jsonify({
            "price": round(predicted_price, 2),
            "difference": round(difference, 2),
            "days": days_diff
        })

    except Exception as e:
        return jsonify({"error": str(e)})


# ---------------- LIVE PRICE ----------------
@app.route("/live-price")
def live_price():
    base_price = float(data['GoldPrice_INR_per_10g'].iloc[-1])

    # simulate fluctuation
    price = base_price + random.uniform(-200, 200)

    triggered = []
    global alerts
    remaining_alerts = []

    for a in alerts:
        if price >= a:
            triggered.append(a)
        else:
            remaining_alerts.append(a)

    alerts = remaining_alerts

    return jsonify({
        "price": round(price, 2),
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