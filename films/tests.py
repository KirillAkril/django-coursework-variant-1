"""Тесты API каталога, отзывов и экспорта."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from films.models import Genre, Movie, Review
from films.resources import MovieResource

class ReviewApiTests(TestCase):
    """Проверяет API каталога и личных отзывов."""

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
        self.staff = user_model.objects.create_user(
            username="staff",
            password="test-pass-123",
            is_staff=True,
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
        """Проверяет создание отзыва вошедшим пользователем."""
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
        invalid_response = self.client.post(
            "/api/reviews/",
            {
                "movie": self.movie.id,
                "rating": 11,
                "text": "Оценка выше максимальной",
            },
            format="json",
        )

        self.assertEqual(invalid_response.status_code, 400)
        self.assertIn("rating", invalid_response.data)
        self.assertEqual(Review.objects.count(), 1)

    def test_rating_one_is_allowed_and_zero_is_rejected(self):
        """Проверяет нижнюю границу оценки."""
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
        """Запрещает гостю создавать отзыв."""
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
        """Показывает пользователю только его отзывы."""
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

    def test_user_can_delete_own_review(self):
        """Разрешает пользователю удалять собственный отзыв."""
        review = Review.objects.create(
            movie=self.movie,
            owner=self.anna,
            rating=8,
            text="Мой отзыв",
        )

        self.client.force_authenticate(user=self.anna)
        response = self.client.delete(
            f"/api/reviews/{review.id}/"
        )

        self.assertEqual(response.status_code, 204)
        self.assertFalse(
            Review.objects.filter(id=review.id).exists()
        )
        self.assertEqual(Review.objects.count(), 0)

    def test_user_cannot_delete_another_users_review(self):
        """Запрещает пользователю удалять чужой отзыв."""
        review = Review.objects.create(
            movie=self.movie,
            owner=self.boris,
            rating=7,
            text="Чужой отзыв",
        )

        self.client.force_authenticate(user=self.anna)
        response = self.client.delete(
            f"/api/reviews/{review.id}/"
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Review.objects.filter(id=review.id).exists()
        )
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(
            Review.objects.get(id=review.id).owner,
            self.boris,
        )

    def test_movie_list_has_ten_items_per_page_and_unique_ids(self):
        """Проверяет размер и уникальность страниц каталога."""
        for _ in range(10):
            Movie.objects.create(
                title="Одинаковое название",
                year=2020,
                duration_min=90,
            )

        first_page = self.client.get("/api/movies/")
        second_page = self.client.get("/api/movies/?page=2")

        self.assertEqual(first_page.status_code, 200)
        self.assertEqual(first_page.data["count"], 11)
        self.assertEqual(len(first_page.data["results"]), 10)
        self.assertEqual(len(second_page.data["results"]), 1)

        ids = [
            movie["id"]
            for movie in first_page.data["results"] + second_page.data["results"]
        ]
        self.assertEqual(len(set(ids)), 11)
    def test_catalog_filters_combination_and_empty_result(self):
        """Проверяет фильтры, их сочетание и пустой результат."""
        drama = self.movie.genres.get(name="Драма")
        science_fiction = Genre.objects.create(name="Фантастика")

        solaris = Movie.objects.create(
            title="Солярис",
            year=1972,
            duration_min=167,
        )
        solaris.genres.add(drama)

        series = Movie.objects.create(
            title="Город историй",
            year=2020,
            duration_min=45,
            is_series=True,
            archived=False,
        )
        series.genres.add(science_fiction)

        archived_movie = Movie.objects.create(
            title="Старая лента",
            year=2020,
            duration_min=100,
            is_series=False,
            archived=True,
        )
        archived_movie.genres.add(science_fiction)

        by_genre = self.client.get(f"/api/movies/?genre={drama.id}")
        by_year = self.client.get("/api/movies/?year=2020")
        by_duration = self.client.get("/api/movies/?min_duration=90")
        series_only = self.client.get("/api/movies/?is_series=true")
        not_archived = self.client.get("/api/movies/?archived=false")
        combined = self.client.get(
            "/api/movies/?year=2020&is_series=false"
        )
        empty = self.client.get("/api/movies/?genre=999")

        self.assertEqual(by_genre.data["count"], 2)
        self.assertEqual(by_year.data["count"], 3)
        self.assertEqual(by_duration.data["count"], 3)
        self.assertEqual(series_only.data["count"], 1)
        self.assertEqual(not_archived.data["count"], 3)
        self.assertEqual(combined.data["count"], 2)
        self.assertEqual(empty.status_code, 200)
        self.assertEqual(empty.data["count"], 0)
        self.assertEqual(empty.data["results"], [])
    def test_search_finds_part_of_movie_title(self):
        """Находит фильм по части названия."""
        Movie.objects.create(
            title="Солярис",
            year=1972,
            duration_min=167,
        )

        response = self.client.get("/api/movies/?search=Орбит")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["id"],
            self.movie.id,
        )
    def test_recent_action_returns_movies_from_current_year(self):
        """Возвращает фильмы текущего года."""
        current_year = timezone.localdate().year
        current_movie = Movie.objects.create(
            title="Премьера этого года",
            year=current_year,
            duration_min=100,
        )
        Movie.objects.create(
            title="Премьера прошлого года",
            year=current_year - 1,
            duration_min=100,
        )

        response = self.client.get("/api/movies/recent/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["id"],
            current_movie.id,
        )
    def test_movie_history_keeps_old_and_new_year(self):
        """Сохраняет старое и новое значения в истории."""
        movie = Movie.objects.get(pk=self.movie.pk)
        old_year = movie.year
        movie.year = old_year + 1
        movie.save()

        history = list(
            movie.history.order_by("history_date", "history_id")
        )

        self.assertEqual(len(history), 2)
        self.assertEqual(history[0].year, old_year)
        self.assertEqual(history[1].year, old_year + 1)
    def test_empty_export_keeps_column_headers(self):
        """Оставляет заголовки при пустой выгрузке."""
        dataset = MovieResource().export(queryset=Movie.objects.none())

        self.assertEqual(len(dataset), 0)
        self.assertEqual(
            dataset.headers,
            [
                "ID",
                "Название",
                "Жанры",
                "Год выпуска",
                "Продолжительность, мин",
                "Сериал",
                "В архиве",
                "Количество отзывов",
            ],
        )
    def test_movie_year_must_be_between_1888_and_current_year(self):
        """Отклоняет год вне допустимого диапазона."""
        self.client.force_authenticate(user=self.staff)
        current_year = timezone.localdate().year

        valid_response = self.client.post(
            "/api/movies/",
            {
                "title": "Фильм 1888 года",
                "year": 1888,
                "duration_min": 90,
            },
            format="json",
        )
        self.assertEqual(valid_response.status_code, 201)
        count_after_valid = Movie.objects.count()

        for invalid_year in (1887, current_year + 1):
            response = self.client.post(
                "/api/movies/",
                {
                    "title": "Недопустимый год",
                    "year": invalid_year,
                    "duration_min": 90,
                },
                format="json",
            )
            self.assertEqual(response.status_code, 400)
            self.assertIn("year", response.data)
            self.assertEqual(Movie.objects.count(), count_after_valid)


    def test_movie_duration_must_be_positive(self):
        """Отклоняет нулевую длительность фильма."""
        self.client.force_authenticate(user=self.staff)

        valid_response = self.client.post(
            "/api/movies/",
            {
                "title": "Фильм с минимальной длительностью",
                "year": timezone.localdate().year,
                "duration_min": 1,
            },
            format="json",
        )
        self.assertEqual(valid_response.status_code, 201)
        count_after_valid = Movie.objects.count()

        invalid_response = self.client.post(
            "/api/movies/",
            {
                "title": "Фильм с нулевой длительностью",
                "year": timezone.localdate().year,
                "duration_min": 0,
            },
            format="json",
        )
        self.assertEqual(invalid_response.status_code, 400)
        self.assertIn("duration_min", invalid_response.data)
        self.assertEqual(Movie.objects.count(), count_after_valid)


    def test_guest_cannot_create_movie(self):
        """Не разрешает гостю создавать фильм."""
        response = self.client.post(
            "/api/movies/",
            {
                "title": "Фильм от гостя",
                "year": 2020,
                "duration_min": 90,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Movie.objects.count(), 1)
    def test_movie_action_creates_review_for_url_movie(self):
        """Создаёт отзыв для фильма из адреса."""
        self.client.force_authenticate(user=self.anna)

        response = self.client.post(
            f"/api/movies/{self.movie.id}/create-reviews/",
            {
                "rating": 9,
                "text": "Отзыв через действие фильма",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        review = Review.objects.get()
        self.assertEqual(review.movie, self.movie)
        self.assertEqual(review.owner, self.anna)
        self.assertEqual(review.rating, 9)


    def test_guest_cannot_create_review_with_movie_action(self):
        """Запрещает гостю создавать отзыв через действие фильма."""
        response = self.client.post(
            f"/api/movies/{self.movie.id}/create-reviews/",
            {
                "rating": 9,
                "text": "Отзыв гостя",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Review.objects.count(), 0)


    def test_movie_action_rejects_invalid_rating(self):
        """Отклоняет недопустимую оценку через действие фильма."""
        self.client.force_authenticate(user=self.anna)

        response = self.client.post(
            f"/api/movies/{self.movie.id}/create-reviews/",
            {
                "rating": 0,
                "text": "Недопустимая оценка",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("rating", response.data)
        self.assertEqual(Review.objects.count(), 0)
