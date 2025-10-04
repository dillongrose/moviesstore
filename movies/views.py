from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie, Review, Petition, Vote
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

def index(request):
    search_term = request.GET.get('search')
    if search_term:
        movies = Movie.objects.filter(name__icontains=search_term)
    else:
        movies = Movie.objects.all()

    template_data = {}
    template_data['title'] = 'Movies'
    template_data['movies'] = movies
    return render(request, 'movies/index.html', {'template_data': template_data})

def show(request, id):
    movie = Movie.objects.get(id=id)
    reviews = Review.objects.filter(movie=movie)

    template_data = {}
    template_data['title'] = movie.name
    template_data['movie'] = movie
    template_data['reviews'] = reviews
    return render(request, 'movies/show.html', {'template_data': template_data})

@login_required
def create_review(request, id):
    if request.method == 'POST' and request.POST['comment'] != '':
        movie = Movie.objects.get(id=id)
        review = Review()
        review.comment = request.POST['comment']
        review.movie = movie
        review.user = request.user
        review.save()
        return redirect('movies.show', id=id)
    else:
        return redirect('movies.show', id=id)

@login_required
def edit_review(request, id, review_id):
    review = get_object_or_404(Review, id=review_id)
    if request.user != review.user:
        return redirect('movies.show', id=id)

    if request.method == 'GET':
        template_data = {}
        template_data['title'] = 'Edit Review'
        template_data['review'] = review
        return render(request, 'movies/edit_review.html', {'template_data': template_data})
    elif request.method == 'POST' and request.POST['comment'] != '':
        review = Review.objects.get(id=review_id)
        review.comment = request.POST['comment']
        review.save()
        return redirect('movies.show', id=id)
    else:
        return redirect('movies.show', id=id)

@login_required
def delete_review(request, id, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    review.delete()
    return redirect('movies.show', id=id)

def petitions(request):
    petitions_list = Petition.objects.all().order_by('-created_at')
    
    template_data = {}
    template_data['title'] = 'Movie Petitions'
    template_data['petitions'] = petitions_list
    return render(request, 'movies/petitions.html', {'template_data': template_data})

def petition_detail(request, petition_id):
    petition = get_object_or_404(Petition, id=petition_id)
    
    # Increment view count
    petition.views += 1
    petition.save()
    
    template_data = {}
    template_data['title'] = f'Petition: {petition.movie_title}'
    template_data['petition'] = petition
    return render(request, 'movies/petition_detail.html', {'template_data': template_data})

@login_required
def create_petition(request):
    if request.method == 'POST':
        movie_title = request.POST.get('movie_title', '').strip()
        description = request.POST.get('description', '').strip()
        
        if movie_title and description:
            petition = Petition()
            petition.movie_title = movie_title
            petition.description = description
            petition.created_by = request.user
            petition.save()
            return redirect('movies.petitions')
    
    template_data = {}
    template_data['title'] = 'Create Movie Petition'
    return render(request, 'movies/create_petition.html', {'template_data': template_data})

@login_required
@require_POST
def vote_petition(request, petition_id):
    petition = get_object_or_404(Petition, id=petition_id)
    vote, created = Vote.objects.get_or_create(user=request.user, petition=petition)
    
    if not created:
        # Vote already exists, so remove it (unvote)
        vote.delete()
        voted = False
    else:
        # Vote was created
        voted = True
    
    vote_count = petition.get_vote_count()
    
    return JsonResponse({
        'voted': voted,
        'vote_count': vote_count
    })