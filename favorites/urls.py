from django.urls import path

from .views import FavoriteDeleteView, FavoriteListView

urlpatterns = [
    path('', FavoriteListView.as_view(), name='favorites'),
    path('<int:book_id>/', FavoriteDeleteView.as_view(), name='favorite-delete'),
]
