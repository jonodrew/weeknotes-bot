import os
from atproto import (
    Client,
    models,
)
# Bluesky credentials
BLUESKY_USERNAME = os.getenv("BLUESKY_USERNAME")
BLUESKY_PASSWORD = os.getenv("BLUESKY_PASSWORD")


import logging
logger = logging.getLogger()
logger.setLevel("INFO")

logger.info("Set up logger")

def client() -> Client:
    """
    :return:an instance of the logged-in client
    """
    c = Client("https://bsky.social")
    c.login(BLUESKY_USERNAME, BLUESKY_PASSWORD)
    print("Created client")
    return c

def author_check(handle: str) -> bool:
    """
    Confirm if the author is on the 'good' list.

    :param handle:
    :return:
    """
    return True

def repost_mentions(robot: Client) -> None:
    last_seen_at = robot.get_current_time_iso()
    params_class = models.AppBskyNotificationListNotifications.Params
    response = robot.app.bsky.notification.list_notifications(params_class(reasons=["mention"]))
    print("Got notifications")
    for notification in response.notifications:
        if not notification.is_read and author_check(notification.author.handle):
            robot.repost(notification.uri, notification.cid)
            # mark notifications as processed (isRead=True)
            robot.app.bsky.notification.update_seen({'seen_at': last_seen_at})
            print('Successfully processed notification. Last seen at:', last_seen_at)


def lambda_handler(event, context):
    logger.info("Event handled")
    repost_mentions(client())
