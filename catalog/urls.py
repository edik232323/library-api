from rest_framework.routers import DefaultRouter

from .views import AuthorViewSet, BookViewSet, GenreViewSet

router = DefaultRouter()
router.register('genres', GenreViewSet)
router.register('authors', AuthorViewSet)
router.register('books', BookViewSet, basename='book')

urlpatterns = router.urls
