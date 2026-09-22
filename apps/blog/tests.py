from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from .models import Category, Post, PostAnalytics, Heading
from django.conf import settings    

# Create your tests here.
class CategoryModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name="Test Category",
            title="Test Title",
            description="Test Description",
            slug="test-category"
        )
    def test_category_creation(self):
        self.assertEqual(self.category.name, "Test Category")
        self.assertEqual(self.category.title, "Test Title")
        self.assertEqual(self.category.description, "Test Description")
        self.assertEqual(self.category.slug, "test-category")   
        
class PostModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name="Test Category",
            title="Test Title",
            description="Test Description",
            slug="test-category"
        )
        self.post = Post.objects.create(
            title="Test Post",
            description="Test Post Description",
            content="Test Content",
            keywords="test, post",
            slug="test-post",
            category=self.category,
            status="published"
        )
    def test_post_creation(self):
        self.assertEqual(self.post.title, "Test Post")
        self.assertEqual(self.post.description, "Test Post Description")
        self.assertEqual(self.post.content, "Test Content")
        self.assertEqual(self.post.keywords, "test, post")
        self.assertEqual(self.post.slug, "test-post")
        self.assertEqual(self.post.category, self.category)
        self.assertEqual(self.post.status, "published")
        
    def test_post_published_manager(self):
        self.assertTrue(Post.postobjects.filter(status="published").exists())   
        
class PostAnalyticsModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name="Test Category",
            slug="test-category"
        )
        self.post = Post.objects.create(
            title="Test Post",
            description="Test Post Description",
            content="Test Content",
            keywords="test, post",
            slug="test-post",
            category=self.category,
            status="published"
        )
        self.analytics = PostAnalytics.objects.create(post=self.post)
        
    def test_click_through_rate_update(self):
        self.analytics.increment_impression()
        self.analytics.increment_click()
        self.analytics.refresh_from_db()
        self.assertEqual(self.analytics.click_through_rate, 100.0)  
        
        
class HeadingModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name="Test Category",
            slug="test-category"
        )
        self.post = Post.objects.create(
            title="Test Post",
            description="Test Post Description",
            content="Test Content",
            keywords="test, post",
            slug="test-post",
            category=self.category,
            status="published"
        )
        
        self.heading = Heading.objects.create(
            post=self.post,
            title="Test Heading",
            slug="heading-1",
            level=1,
            order=1
        )
        
    def test_heading_creation(self):
        self.assertEqual(self.heading.slug,"heading-1")
        self.assertEqual(self.heading.level, 1)    
           
# views test
class PostViewsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.category = Category.objects.create(
            name="Test Category",
            slug="test-category"
        )

        self.api_key = settings.VALID_API_KEYS[0]

        self.post = Post.objects.create(
            title="Test Post 1",
            description="Test Post Description 1",
            content="Test Content 1",
            slug="test-post-1",
            category=self.category,
            status="published"
        )
        
    def test_get_post_list(self):
        url= reverse('post-list')
        response = self.client.get(
            url,
            HTTP_API_KEY=self.api_key
        )
        print(response.json())
        data = response.json()
        self.assertIn('success', data)
        self.assertTrue(data['success'])

        self.assertIn('status', data)
        self.assertEqual(data['status'], 200)

        self.assertIn('results', data)
        self.assertEqual(data['count'], 1)
        
        results=data['results']
        self.assertEqual(len(results), 1)
        
        post_data = results[0]
        self.assertEqual(post_data['id'], str(self.post.id))
        self.assertEqual(post_data['title'], "Test Post 1")
        self.assertEqual(post_data['description'], self.post.description)
        self.assertIn('thumbnail', post_data)
        self.assertEqual(post_data['slug'], self.post.slug)
        
        category_data= post_data['category']
        self.assertEqual(category_data['name'], self.category.name) 
        self.assertEqual(category_data['slug'], self.category.slug)
        
        self.assertEqual(post_data['view_count'], 0)
        self.assertIsNone(data['next'])
        self.assertIsNone(data['previous'])
