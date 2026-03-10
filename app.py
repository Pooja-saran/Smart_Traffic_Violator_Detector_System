from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import qrcode
import os

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///traffic.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Violation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle = db.Column(db.String(20))
    violation = db.Column(db.String(100))
    location = db.Column(db.String(100))
    date = db.Column(db.String(20))
    fine = db.Column(db.Integer)
    status = db.Column(db.String(20), default="Unpaid")


@app.route('/')
def index():
    return render_template("index.html")


@app.route('/add', methods=['GET', 'POST'])
def add_violation():

    if request.method == 'POST':

        vehicle = request.form['vehicle']
        violation = request.form['violation']
        location = request.form['location']
        date = request.form['date']
        fine = request.form['fine']

        record = Violation(
            vehicle=vehicle,
            violation=violation,
            location=location,
            date=date,
            fine=fine
        )

        db.session.add(record)
        db.session.commit()

        url = "http://127.0.0.1:5000/status/" + str(record.id)

        img = qrcode.make(url)

        if not os.path.exists("static"):
            os.makedirs("static")

        img.save("static/qr_" + str(record.id) + ".png")

        return redirect(url_for('history'))

    return render_template("add_violation.html")


@app.route('/history')
def history():
    records = Violation.query.all()
    return render_template("history.html", records=records)


@app.route('/status/<int:id>')
def status(id):
    record = Violation.query.get(id)
    return render_template("status.html", record=record)


@app.route('/pay/<int:id>')
def pay(id):
    record = Violation.query.get(id)
    record.status = "Paid"
    db.session.commit()
    return redirect(url_for('history'))


@app.route('/delete/<int:id>')
def delete(id):
    record = Violation.query.get(id)
    db.session.delete(record)
    db.session.commit()
    return redirect(url_for('history'))


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    record = Violation.query.get(id)

    if request.method == 'POST':

        record.vehicle = request.form['vehicle']
        record.violation = request.form['violation']
        record.location = request.form['location']
        record.date = request.form['date']
        record.fine = request.form['fine']

        db.session.commit()

        return redirect(url_for('history'))

    return render_template("edit_violation.html", record=record)


if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)