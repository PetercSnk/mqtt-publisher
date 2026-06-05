from datetime import datetime, timedelta

from astral import LocationInfo
from astral.sun import sun
from pytz import timezone
from sqlalchemy import select

from app.models.publish import Topic, History
from app.extensions import scheduler, db, mqtt


def publishMessage(topic, message):
    """Publishes a message to the topic and records its execution date.
    """
    mqtt.publish(topic.name, message)
    record = History(topic=topic, message=message, execution=datetime.now())
    db.session.add(record)
    db.session.commit()


def automationLoop(topicId):
    """Main loop that publishes messages then re-schedules itself to execute at
    a later date."""
    with scheduler.app.app_context():
        topic = db.session.scalar(select(Topic).where(Topic.id == topicId))
        publishMessage(topic, topic.automate.message)
        addJob(topic, getNextRunDate(topic))


def removeJob(jobId):
    """Removes job with the given id. Does nothing if job doesn't exist.
    """
    if scheduler.get_job(jobId) is None:
        return
    else:
        scheduler.remove_job(jobId)


def addJob(topic, runDate):
    """Schedules the automation loop to start on the date given. Existing jobs
    for the topic are removed first.
    """
    removeJob(topic.name)
    scheduler.add_job(func=automationLoop,
                      trigger="date",
                      run_date=runDate,
                      id=topic.name,
                      name=topic.name,
                      args=[topic.id])


def getNextRunDate(topic):
    """Returns the current datetime + the interval stored in the automate table
    for the given topic. If sunrise or sunset mode is used the time will be
    adjusted.
    """
    intervalHours = timedelta(hours=topic.automate.intervalHours)
    nextRunDate = datetime.now().replace(microsecond=0) + intervalHours
    if topic.automate.mode == "default":
        return nextRunDate
    elif topic.automate.mode == "sunrise":
        s = getSunTimes(nextRunDate)
        return s["sunrise"].replace(microsecond=0)
    elif topic.automate.mode == "sunset":
        s = getSunTimes(nextRunDate)
        return s["sunset"].replace(microsecond=0)


def getSunTimes(date):
    """Returns a sun object from astral for the given location.
    """
    config = scheduler.app.config
    city = LocationInfo(config["CITY"], config["COUNTRY"], config["TIMEZONE"],
                        config["LATITUDE"], config["LONGITUDE"])
    tz = timezone(config["TIMEZONE"])
    return sun(city.observer, date=date, tzinfo=tz)
