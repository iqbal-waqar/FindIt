from ui.screens.feed_screen import FeedScreen
from ui.screens.item_detail_screen import ItemDetailScreen
from ui.screens.lost_alerts_screen import LostAlertsScreen
from ui.screens.my_claims_screen import MyClaimsScreen
from ui.screens.my_posts_screen import MyPostsScreen
from ui.screens.post_item_screen import PostItemScreen
from ui.screens.profile_screen import ProfileScreen

# name used in app.navigate(...) -> screen class
SCREENS = {
    "feed": FeedScreen,
    "post": PostItemScreen,
    "item": ItemDetailScreen,
    "my_posts": MyPostsScreen,
    "my_claims": MyClaimsScreen,
    "alerts": LostAlertsScreen,
    "profile": ProfileScreen,
}
