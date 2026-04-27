from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")
db = client["event_db"]
collection = db["events"]

# Home page
@app.route('/')
def home():
    return render_template('index.html')


# CREATE
@app.route('/create_event', methods=['POST'])
def create_event():
    event_name = request.form['event_name']
    event_type = request.form['event_type']
    coordinator_name = request.form.get('coordinator_name')
    volunteers = request.form.get('volunteers')

    coordinator_list = []
    if coordinator_name:
        coordinator_list = [c.strip() for c in coordinator_name.split(",") if c.strip()]

    volunteers_list = []
    if volunteers:
        volunteers_list = [v.strip() for v in volunteers.split(",") if v.strip()]

    

    status = request.form['status']

    collection.insert_one({
        "event_name": event_name,
        "event_type": event_type,
        "coordinators": coordinator_list,
        "volunteers": volunteers_list,
        "status": status
    })

    return redirect(url_for('show_events'))


# READ
@app.route('/events')
def show_events():
    events = list(collection.find())
    return render_template('events.html', events=events)


# DELETE (POST for safety)
@app.route('/delete_event/<id>', methods=['POST'])
def delete_event(id):
    collection.delete_one({"_id": ObjectId(id)})
    return redirect(url_for('show_events'))


# EDIT PAGE
@app.route('/edit_event/<id>')
def edit_event(id):
    event = collection.find_one({"_id": ObjectId(id)})
    return render_template('edit_event.html', event=event)


# UPDATE
@app.route('/update_event/<id>', methods=['POST'])
def update_event(id):
    event_name = request.form['event_name']
    event_type = request.form['event_type']
    coordinator_name = request.form['coordinator_name']
    volunteers = request.form.get('volunteers')

    volunteers_list = [v.strip() for v in volunteers.split(",")] if volunteers else []

    status = request.form['status']

    collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": {
            "event_name": event_name,
            "event_type": event_type,
            "coordinator_name": coordinator_name,
            "status": status,
            "volunteers": volunteers_list
        }}
    )

    return redirect(url_for('show_events'))

@app.route("/events/<event_id>/team", methods=["GET"])
def team_dashboard(event_id):
    event = collection.find_one({"_id": ObjectId(event_id)})
    if not event:
        return "Event not found", 404
    return render_template("Team.html", event=event)


@app.route("/events/<event_id>/register")
def register(event_id):
    return f"Registration Page for {event_id}"

if __name__ == '__main__':
    app.run(debug=True)