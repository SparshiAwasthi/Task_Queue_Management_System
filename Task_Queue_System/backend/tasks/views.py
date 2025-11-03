from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Task
from .tasks import process_task
from django.contrib.auth.models import User

@api_view(['POST'])
def create_task(request):
    username = request.data.get('username')
    user, _ = User.objects.get_or_create(username=username)
    task = Task.objects.create(
        user=user,
        name=request.data.get('name'),
        description=request.data.get('description', "")
    )
    process_task.delay(task.id)
    return Response({"task_id": task.id, "status": task.status}, status=status.HTTP_201_CREATED)

@api_view(['GET'])
def get_task(request, pk):
    try:
        task = Task.objects.get(id=pk)
        return Response({
            "id": task.id,
            "user": task.user.username,
            "name": task.name,
            "description": task.description,
            "status": task.status,
            "result": task.result,
        })
    except Task.DoesNotExist:
        return Response({"error": "Task not found"}, status=404)

@api_view(['GET'])
def list_tasks(request):
    status_filter = request.GET.get('status')
    username = request.GET.get('username')

    tasks = Task.objects.all()
    if username:
        tasks = tasks.filter(user__username=username)
    if status_filter:
        tasks = tasks.filter(status=status_filter)

    data = [{
        "id": t.id,
        "name": t.name,
        "status": t.status,
        "user": t.user.username
    } for t in tasks]

    return Response(data)

@api_view(['PUT'])
def update_task(request, pk):
    try:
        task = Task.objects.get(id=pk)
        task.name = request.data.get('name', task.name)
        task.description = request.data.get('description', task.description)
        task.save()
        return Response({"message": "Task updated successfully"})
    except Task.DoesNotExist:
        return Response({"error": "Task not found"}, status=404)

@api_view(['DELETE'])
def delete_task(request, pk):
    try:
        task = Task.objects.get(id=pk)
        task.delete()
        return Response({"message": "Task deleted"})
    except Task.DoesNotExist:
        return Response({"error": "Task not found"}, status=404)
