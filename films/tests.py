from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from films.models import Genre, Movie, Review


class ReviewApiTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.anna = user_model.objects.create_user(
            username="anna",
            password="test-pass-123",
        )
        self.boris = user_model.objects.create_user(
            username="boris",
            password="test-pass-123",
        )
        genre = Genre.objects.create(name="Драма")
        self.movie = Movie.objects.create(
            title="Орбита",
            year=2020,
            duration_min=124,
        )
        self.movie.genres.add(genre)
        self.client = APIClient()

    def test_authenticated_user_can_create_review(self):
        self.client.force_authenticate(user=self.anna)
        response = self.client.post(
            "/api/reviews/",
            {
                "movie": self.movie.id,
                "rating": 10,
                "text": "Точный финал",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        review = Review.objects.get()
        self.assertEqual(review.owner, self.anna)
        self.assertEqual(review.rating, 10)

    def test_rating_one_is_allowed_and_zero_is_rejected(self):
        self.client.force_authenticate(user=self.anna)
        valid_response = self.client.post(
            "/api/reviews/",
            {
                "movie": self.movie.id,
                "rating": 1,
                "text": "Минимальная оценка",
            },
            format="json",
        )
        self.assertEqual(valid_response.status_code, 201)

        invalid_response = self.client.post(
            "/api/reviews/",
            {
                "movie": self.movie.id,
                "rating": 0,
                "text": "Ниже минимальной оценки",
            },
            format="json",
        )

        self.assertEqual(invalid_response.status_code, 400)
        self.assertIn("rating", invalid_response.data)
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(Review.objects.get().rating, 1)

    def test_anonymous_user_cannot_create_review(self):
        response = self.client.post(
            "/api/reviews/",
            {
                "movie": self.movie.id,
                "rating": 8,
                "text": "Отзыв гостя",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Review.objects.count(), 0)

    def test_review_list_contains_only_current_users_reviews(self):
        anna_review = Review.objects.create(
            movie=self.movie,
            owner=self.anna,
            rating=8,
            text="Отзыв Anna",
        )
        Review.objects.create(
            movie=self.movie,
            owner=self.boris,
            rating=7,
            text="Отзыв Boris",
        )

        self.client.force_authenticate(user=self.anna)
        response = self.client.get("/api/reviews/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], anna_review.id)
        self.assertEqual(Review.objects.count(), 2)