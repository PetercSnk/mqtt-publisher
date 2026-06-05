import os.path

from flask import render_template, request, redirect, url_for, abort
from sqlalchemy import select

from app.models.publish import Topic, History
from app.publish.forms import TopicForm, AutomateForm, ManualForm
from app.publish import publish
from app.extensions import db, scheduler
from app.publish.jobs import publishMessage, addJob, removeJob


@publish.route("/", methods=["GET", "POST"])
def index():
    """Route for Flask. Displays all topics, allows for creation and deletion,
    and links to the automation and manual publishing pages.
    """
    form = TopicForm()
    if request.method == "POST" and form.validate():
        Topic.create(form.name.data)
        return redirect(url_for(".index"))
    topics = db.session.scalars(select(Topic).order_by(Topic.id)).all()
    query = select(History).order_by(History.execution.desc())
    history = db.session.scalars(query).all()[:10]
    return render_template("publish/index.html", form=form, topics=topics,
                           history=history)


@publish.route("/delete/<int:id>", methods=["GET"])
def delete(id):
    """Route for Flask. Deletes the specified topic.
    """
    topic = getTopicOrAbort(id)
    removeJob(topic.name)
    db.session.delete(topic)
    db.session.commit()
    return redirect(url_for(".index"))


@publish.route("/manual/<int:id>", methods=["GET", "POST"])
def manual(id):
    """Route for Flask. Publishes messages to the specified topic.
    """
    topic = getTopicOrAbort(id)
    form = ManualForm()
    if request.method == "POST" and form.validate():
        publishMessage(topic, form.message.data)
        return redirect(url_for(".manual", id=id))
    return render_template("publish/manual.html", topic=topic, form=form)


@publish.route("/automate/<int:id>", methods=["GET", "POST"])
def automate(id):
    """Route for Flask. Changes automation settings for the specified topic.
    """
    topic = getTopicOrAbort(id)
    form = AutomateForm()
    if request.method == "POST" and form.validate():
        settings = {
            "enable": form.enable.data,
            "start": form.start.data,
            "intervalHours": form.intervalHours.data,
            "mode": form.mode.data,
            "message": form.message.data
        }
        topic.updateAutomate(settings)
        if topic.automate.enable:
            addJob(topic, topic.automate.start)
        else:
            removeJob(topic.name)
        return redirect(url_for(".automate", id=id))
    form.enable.data = topic.automate.enable
    form.start.data = topic.automate.start
    form.intervalHours.data = topic.automate.intervalHours
    form.mode.data = topic.automate.mode
    form.message.data = topic.automate.message
    job = scheduler.get_job(topic.name)
    return render_template("publish/automate.html", topic=topic, form=form,
                           job=job)


def getTopicOrAbort(id):
    """Returns the requested topic or responds with bad request (400).
    """
    topic = db.session.scalar(select(Topic).where(Topic.id == id))
    if topic is None:
        abort(400)
    return topic


@publish.route("/logs", defaults={"id": 0})
@publish.route("/logs/<int:id>", methods=["GET"])
def logs(id):
    """Route for Flask. Displays logging messages.
    """
    file = "./logs/app.log"
    maxBackups = 5
    ids = [n for n in range(maxBackups)]
    if id > 0:
        file += ("." + str(id))
    if os.path.isfile(file):
        with open(file) as f:
            content = f.read()
        return render_template("publish/logs.html", content=content, ids=ids)
    else:
        abort(400)