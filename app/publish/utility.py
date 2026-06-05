from app.publish import publish


@publish.context_processor
def utility():
    """Functions to be used within the template context.
    """
    def formatDate(datetimeObj):
        """Converts the given datetime object into a more readable format.
        """
        return datetimeObj.strftime("%a %d %b %Y, %I:%M%p")
    return dict(formatDate=formatDate)
