from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.views import APIView
from rest_framework_api.views import StandardAPIView
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.exceptions import NotFound, APIException
import redis
from django.conf import settings
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.core.cache import cache


from .models import Post, Heading, PostAnalytics
from .serializers import PostListSerializer, PostSerializer, HeadingSerializer, PostView, PostView
from .tasks import increment_post_impressions
from core.permissions import HasValidAPIKey
from .utils import get_client_ip
from .tasks import increment_post_views_task

redis_client = redis.StrictRedis(host=settings.REDIS_HOST, port=6379, db=0)


# class PostListView(ListAPIView):
#     queryset = Post.postobjects.all()
#     serializer_class = PostListSerializer

# class PostListView(StandardAPIView):
#     permission_classes=[HasValidAPIKey]


#     def get(self, request, *args, **kwargs):
#         try:
#             #verificar si los datos estan en cache
#             cached_posts= cache.get("post_list")
#             if cached_posts:
#                 #incrementar impresiones en redis para los posts del cache
#                 for post in cached_posts:
#                     redis_client.incr(f"post:impressions:{post.id}")
#                 return self.paginate_response_with_extra(request,cached_posts, extra_data="Extra data here ")
#             #Obtener post de la base de datos si no estan en cache
#             posts = Post.postobjects.all()

#             if not posts.exists():
#                 raise NotFound(detail="No posts found")
#             #serializamos los datos
#             serialized_posts = PostListSerializer(posts, many=True).data
#             #guardamos los datos en el cache
#             cache.set("post_list", serialized_posts, timeout=60*5)
#             #Guarda datos en el cache
#             for post in posts:
#                 redis_client.incr(f"post:impressions:{post.id}")


#         except Post.DoesNotExist:
#             raise NotFound(detail="No posts found")
#         except Exception as e:
#             raise APIException(detail=f"An unexpected error occurred: {str(e)}")

#         return self.paginate_response_with_extra(request, serialized_posts, extra_data="Extra data here ")


class PostListView(StandardAPIView):
    permission_classes = [HasValidAPIKey]

    def get(self, request, *args, **kwargs):
        try:
            cached_posts = cache.get("post_list")

            if cached_posts:
                for post in cached_posts:
                    redis_client.incr(
                        f"post:impressions:{post['id']}"
                    )

                return self.paginate(
                    request,
                    cached_posts
                )

            posts = Post.postobjects.all()

            if not posts.exists():
                raise NotFound(detail="No posts found")

            serialized_posts = PostListSerializer(
                posts,
                many=True
            ).data

            cache.set(
                "post_list",
                serialized_posts,
                timeout=60 * 5
            )

            for post in posts:
                redis_client.incr(
                    f"post:impressions:{post.id}"
                )

            return self.paginate_response_with_extra(
                request,
                serialized_posts,
                extra_data="Extra data here"
            )

        except Post.DoesNotExist:
            raise NotFound(detail="No posts found")

        except Exception as e:
            raise APIException(
                detail=f"An unexpected error occurred: {str(e)}"
            )


class PostDetailView(StandardAPIView):
    permission_classes = [HasValidAPIKey]
    # @method_decorator(cache_page(60*1))

    def get(self, request):
        ip_address = get_client_ip(request)
        slug = request.query_params.get('slug')

        try:
            # verificar si los datos estan en cache
            cached_post = cache.get(f"post_detail:{slug}")
            if cached_post:
                # incrementar las vistas del post
                increment_post_views_task.delay(
                    cached_post['slug'], ip_address)
                return self.response(cached_post, status=status.HTTP_200_OK)
            # si ni esta el cache, obtener el post de la base de datos

            post = Post.postobjects.get(slug=slug)
            serialized_post = PostSerializer(post).data
            # guardar en el cache
            cache.set(f"post_detail:{slug}", serialized_post, timeout=60*5)
            increment_post_views_task.delay(post.slug, ip_address)

        except Post.DoesNotExist:
            raise NotFound(detail="The requested post does not exist")
        except Exception as e:
            raise APIException(
                detail=f"An unexpected error occurred: {str(e)}")

        return self.response(serialized_post)


class PostHeadingsView(StandardAPIView):
    permission_classes = [HasValidAPIKey]

    def get(self, request):
        post_slug = request.query_params.get('slug')
        headings_objects = Heading.objects.filter(post__slug=post_slug)
        serialized_data = HeadingSerializer(headings_objects, many=True).data
        return self.response(serialized_data)


class IncrementPostClickView(StandardAPIView):
    permission_classes = [HasValidAPIKey]

    def post(self, request):
        """ increment the click count for the post with the given slug """
        data = request.data
        try:
            post = Post.postobjects.get(slug=data['slug'])
        except Post.DoesNotExist:
            raise NotFound(detail="The requested post does not exist")

        try:
            post_analytics, created = PostAnalytics.objects.get_or_create(
                post=post)
            post_analytics.increment_click()
        except Exception as e:
            raise APIException(
                detail=f"An error occurred while updating post analytics: {str(e)}")

        return self.response({
            "message": "Click count incremented successfully.",
            "clicks": post_analytics.clicks,


        })
