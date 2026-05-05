from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Task, Team, Comment
from .forms import TaskForm, TeamForm, CommentForm
from accounts.models import User
from django.db.models import Count, Q

@login_required
def home(request):
    personal_tasks = Task.objects.filter(owner=request.user, team__isnull=True)
    assigned_tasks = Task.objects.filter(assigned_to=request.user)
    teams = request.user.teams.all() | Team.objects.filter(created_by=request.user)
    teams = teams.distinct()

    context = {
        'personal_tasks': personal_tasks,
        'assigned_tasks': assigned_tasks,
        'teams': teams,
    }
    return render(request, 'tasks/home.html', context)

@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            messages.success(request, f"Task '{task.title}' created successfully!")
            # Simulate email notification
            if task.assigned_to:
                messages.info(request, f"[Email Sent] Notification sent to {task.assigned_to.email} regarding task assignment.")
            return redirect('home')
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Create Task'})

@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.owner != request.user and task.assigned_to != request.user and not request.user.is_admin():
        messages.error(request, "Permission denied.")
        return redirect('home')
        
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, f"Task '{task.title}' updated successfully!")
            return redirect('home')
    else:
        form = TaskForm(instance=task)

    comments = task.comments.all()
    if request.method == 'POST' and 'comment_submit' in request.POST:
        c_form = CommentForm(request.POST)
        if c_form.is_valid():
            comment = c_form.save(commit=False)
            comment.task = task
            comment.user = request.user
            comment.save()
            return redirect('task_edit', pk=task.pk)
    else:
        c_form = CommentForm()

    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Edit Task', 'task': task, 'comments': comments, 'c_form': c_form})

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.owner == request.user or request.user.is_admin():
        task.delete()
        messages.success(request, "Task deleted.")
    else:
        messages.error(request, "Permission denied.")
    return redirect('home')


@login_required
def team_create(request):
    if request.method == 'POST':
        form = TeamForm(request.POST)
        if form.is_valid():
            team = form.save(commit=False)
            team.created_by = request.user
            team.save()
            form.save_m2m()
            messages.success(request, f"Team '{team.name}' created!")
            return redirect('home')
    else:
        form = TeamForm()
    return render(request, 'tasks/team_form.html', {'form': form, 'title': 'Create Team'})

@login_required
def team_board(request, pk):
    team = get_object_or_404(Team, pk=pk)
    if request.user not in team.members.all() and team.created_by != request.user and not request.user.is_admin():
        messages.error(request, "Access denied to this team.")
        return redirect('home')

    tasks = team.team_tasks.all()
    return render(request, 'tasks/team_board.html', {'team': team, 'tasks': tasks})

@user_passes_test(lambda u: u.is_admin())
def admin_dashboard(request):
    users = User.objects.all()
    teams = Team.objects.all()
    tasks_reports = Task.objects.aggregate(
        total=Count('id'),
        completed=Count('id', filter=Q(status='completed')),
        pending=Count('id', filter=Q(status='pending')),
        in_progress=Count('id', filter=Q(status='in_progress'))
    )

    context = {
        'users': users,
        'teams': teams,
        'reports': tasks_reports,
    }
    return render(request, 'tasks/admin_dashboard.html', context)
