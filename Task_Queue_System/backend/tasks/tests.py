from django.test import TestCase
from django.contrib.auth.models import User
from .models import Task
from rest_framework.test import APIClient
from rest_framework import status

class TaskModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create(username="sparshi")

    def test_create_task(self):
        task = Task.objects.create(
            user=self.user,
            name="Test Task",
            description="Testing model creation"
        )
        self.assertEqual(task.status, "PENDING")
        self.assertEqual(task.user.username, "sparshi")
        self.assertIsNone(task.result)

class TaskAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create(username="sparshi")

    def test_create_task_api(self):
        data = {
            "username": "sparshi",
            "name": "API Test Task",
            "description": "Check API create"
        }
        response = self.client.post("/tasks/create/", data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("task_id", response.data)

    def test_list_tasks_api(self):
        # Create few tasks
        Task.objects.create(user=self.user, name="T1")
        Task.objects.create(user=self.user, name="T2")
        response = self.client.get("/tasks/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(len(response.data) >= 2)

    def test_get_single_task_api(self):
        task = Task.objects.create(user=self.user, name="Single Task")
        response = self.client.get(f"/tasks/{task.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Single Task")

    def test_update_task_api(self):
        task = Task.objects.create(user=self.user, name="Old Name")
        data = {"name": "New Name"}
        response = self.client.put(f"/tasks/{task.id}/update/", data, format='json')
        self.assertEqual(response.status_code, 200)
        task.refresh_from_db()
        self.assertEqual(task.name, "New Name")

    def test_delete_task_api(self):
        task = Task.objects.create(user=self.user, name="Delete Me")
        response = self.client.delete(f"/tasks/{task.id}/delete/")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Task.objects.filter(id=task.id).exists())
