import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.forms import modelform_factory
from .models import Note
from .utils import get_chunks, search, ask_llm

def home(request):
    return render(request, 'notes/home.html')

def about(request):
    return render(request, 'notes/about.html')

def signup(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect('home')
    return render(request, 'notes/signup.html', {'form': form})

@login_required
def dashboard(request):
    NoteForm = modelform_factory(Note, fields=['title', 'file'])
    form = NoteForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        note = form.save(commit=False)
        note.user = request.user
        note.save()
        return redirect('dashboard')
    notes = Note.objects.filter(user=request.user)
    return render(request, 'notes/dashboard.html', {'form': form, 'notes': notes})

@login_required
def note_detail(request, id):
    note = get_object_or_404(Note, id=id, user=request.user)
    chunks = get_chunks(note.file.path)
    question = request.GET.get('q')
    answer = ''
    quiz = []

    # Sawaal ka jawab
    if question:
        chunks = search(chunks, question)
        answer = ask_llm(question, chunks) if chunks else 'Not found in notes.'

    # Summary
    if request.GET.get('summary'):
        answer = ask_llm('Summarize these notes in short bullet points.',
                         chunks[:10])

    # Quiz
    if request.GET.get('quiz'):
        reply = ask_llm(
            'Make 5 multiple choice questions from these notes. '
            'Return only a JSON list. Each item: {"question": "...", '
            '"options": ["...", "...", "...", "..."], "answer": 0} '
            'where answer is the index (0-3) of the correct option.',
            chunks[:10])
        try:
            quiz = json.loads(reply[reply.find('['):reply.rfind(']') + 1])
        except ValueError:
            answer = 'Quiz could not be made. Please try again.'

    return render(request, 'notes/detail.html',
                  {'note': note, 'chunks': chunks,
                   'answer': answer, 'quiz': quiz})