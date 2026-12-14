import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse  # 非同期通信用のJSON返却
from django.contrib.auth.decorators import login_required
from .models import Post, Comment
from .forms import PostForm, CommentForm

from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.forms import UserCreationForm


def timeline(request):
    query = request.GET.get('q')
    if query:
        posts = Post.objects.filter(content__icontains=query).order_by('-created_at')
    else:
        posts = Post.objects.all().order_by('-created_at')
        
    context = {
        'posts': posts,
        'query': query,
    }
    return render(request, 'timeline.html', context)


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    
    if request.method == 'POST':
        # 未ログインの場合はログイン画面へリダイレクト
        if not request.user.is_authenticated:
            return redirect('login')
            
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)  # 一旦DB保存を止める
            comment.post = post                # 投稿を紐付け
            comment.author = request.user      # ログインユーザーを紐付け
            comment.save()                     # 保存
            return redirect('post_detail', pk=pk)
    else:
        form = CommentForm()
        
    return render(request, 'post_detail.html', {'post': post, 'form': form})


# sns/views.py 内の like_post
@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    user = request.user
    
    # 既にいいね済みなら解除、していなければ追加
    if post.likes.filter(id=user.id).exists():
        post.likes.remove(user)
        liked = False
    else:
        post.likes.add(user)
        liked = True
        
    context = {
        'liked': liked,
        'count': post.likes.count(), # total_likes() の代わりに直接 count() を呼ぶと安全です
    }
    return JsonResponse(context)


@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)  # 一旦DB保存を止める
            post.author = request.user      # ログイン中のユーザーをセット
            post.save()                     # 保存
            return redirect('timeline')
    else:
        form = PostForm()
    return render(request, 'post_form.html', {'form': form})


def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)
    
    # 本人以外の編集を拒否
    if request.user != post.author:
        return redirect('post_detail', pk=pk)
    
    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('post_detail', pk=pk)
    else:
        form = PostForm(instance=post)
        
    return render(request, 'post_edit.html', {'form': form, 'post': post})


def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    
    # 本人以外の削除を拒否
    if request.user != post.author:
        return redirect('post_detail', pk=pk)
        
    if request.method == 'POST':
        post.delete()
        return redirect('timeline')
        
    return render(request, 'post_confirm_delete.html', {'post': post})


class SignUpView(CreateView):
    form_class = UserCreationForm
    template_name = 'signup.html'
    success_url = reverse_lazy('login')


# ==========================================
# 第10回課題：外部API 3種類
# ==========================================

# API 1：Dog API（ランダム犬画像）
def dog_api(request):
    res = requests.get('https://dog.ceo/api/breeds/image/random', timeout=5).json()
    return render(request, 'api_dog.html', {'image_url': res.get('message')})


# API 2：PokeAPI（ポケモン検索）
def poke_api(request):
    name = request.GET.get('name', 'pikachu').lower()
    pokemon = None
    if name:
        res = requests.get(f'https://pokeapi.co/api/v2/pokemon/{name}', timeout=5)
        if res.status_code == 200:
            data = res.json()
            pokemon = {
                'name': data['name'],
                'image': data['sprites']['front_default'],
                'height': data['height'],
                'weight': data['weight'],
            }
    return render(request, 'api_poke.html', {'name': name, 'pokemon': pokemon})


# API 3：Zipcloud（郵便番号検索）
def zip_api(request):
    zipcode = request.GET.get('zipcode', '9201180')
    results = []
    if zipcode:
        res = requests.get(f'https://zipcloud.ibsnet.co.jp/api/search?zipcode={zipcode}', timeout=5).json()
        results = res.get('results') or []
    return render(request, 'api_zip.html', {'zipcode': zipcode, 'results': results})