from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from stories.models import Story
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json
from .models import Reel
from .forms import ReelForm


from .forms import (
    CustomUserRegisterForm,
    CustomLoginForm,
    ProfileUpdateForm,
    PostForm
)
from .models import (
    Post,
    CustomUser,
    Conversation,
    Message,
    Follow,
    PostComment,
    ReelComment,
    Like,
)




def reel_list(request):
    reels = Reel.objects.all().order_by('-created_at')
    return render(request, 'reels/reel_list.html', {'reels': reels})

def like_reel(request, reel_id):
    reel = get_object_or_404(Reel, id=reel_id)
    user = request.user
    if user in reel.likes.all():
        reel.likes.remove(user)
        liked = False
    else:
        reel.likes.add(user)
        liked = True
    return JsonResponse({'liked': liked, 'count': reel.likes.count()})

def add_comment(request, reel_id):
    if request.method == 'POST':
        reel = get_object_or_404(Reel, id=reel_id)
        text = request.POST.get('text')
        comment = Comment.objects.create(reel=reel, author=request.user, text=text)
        return JsonResponse({'author': comment.author.username, 'text': comment.text})

@login_required
def add_reel_view(request):
    if request.method == "POST":
        form = ReelForm(request.POST, request.FILES)
        if form.is_valid():
            reel = form.save(commit=False)
            reel.author = request.user
            reel.save()
            return redirect('reel_list')  # 🔥 MUHIM
    else:
        form = ReelForm()

    return render(request, 'reels/add_reel.html', {'form': form})

def reel_list_view(request):
    reels = Reel.objects.select_related('author').order_by('-created_at')
    return render(request, 'reels/reel_list.html', {'reels': reels})


def home_view(request):
    posts = Post.objects.select_related('author').order_by('-created_at')

    posts_with_data = []
    for post in posts:
        likes_count = Like.objects.filter(post=post).count()

        is_liked = False
        if request.user.is_authenticated:
            is_liked = Like.objects.filter(post=post, user=request.user).exists()

        posts_with_data.append({
            'post': post,
            'likes_count': likes_count,
            'is_liked': is_liked,
        })

    return render(request, 'home.html', {
        'posts_with_data': posts_with_data
    })


def search_users_view(request):
    query = request.GET.get('q', '').strip()
    users_data = []

    if query:
        users = CustomUser.objects.filter(username__icontains=query)[:8]

        for user in users:
            avatar_url = user.avatar.url if user.avatar else '/media/avatar.jpg'
            users_data.append({
                'username': user.username,
                'bio': user.bio or '',
                'avatar': avatar_url,
                'profile_url': f'/user/{user.username}/'
            })

    return JsonResponse({'users': users_data})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = CustomUserRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('profile')
    else:
        form = CustomUserRegisterForm()

    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('profile')
    else:
        form = CustomLoginForm()

    return render(request, 'login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def profile_user_view(request, username):
    profile_user = get_object_or_404(CustomUser, username=username)
    user_posts = Post.objects.filter(author=profile_user).order_by('-created_at')

    is_following = False
    if request.user != profile_user:
        is_following = Follow.objects.filter(
            follower=request.user,
            following=profile_user
        ).exists()

    followers_count = Follow.objects.filter(following=profile_user).count()
    following_count = Follow.objects.filter(follower=profile_user).count()

    return render(request, 'user_profile.html', {
        'user_profile': profile_user,
        'user_posts': user_posts,
        'is_following': is_following,
        'followers_count': followers_count,
        'following_count': following_count,
    })


@login_required
def profile_view(request):
    user_posts = Post.objects.filter(author=request.user).order_by('-created_at')

    followers_count = Follow.objects.filter(following=request.user).count()
    following_count = Follow.objects.filter(follower=request.user).count()

    return render(request, 'profile.html', {
        'user_obj': request.user,
        'user_posts': user_posts,
        'followers_count': followers_count,
        'following_count': following_count,
    })


@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'edit_profile.html', {'form': form})


@login_required
def add_post_view(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('home')
    else:
        form = PostForm()

    return render(request, 'add_post.html', {'form': form})


def post_detail_view(request, post_id):
    post = get_object_or_404(Post.objects.select_related('author'), id=post_id)

    post.views += 1
    post.save(update_fields=['views'])

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')

        text = request.POST.get('text', '').strip()
        if text:
            Comment.objects.create(
                user=request.user,
                post=post,
                text=text
            )
            return redirect('post_detail', post_id=post.id)

    comments = Comment.objects.filter(post=post).select_related('user').order_by('-created_at')

    likes_count = Like.objects.filter(post=post).count()
    is_liked = False
    if request.user.is_authenticated:
        is_liked = Like.objects.filter(post=post, user=request.user).exists()

    return render(request, 'post_detail.html', {
        'post': post,
        'comments': comments,
        'likes_count': likes_count,
        'is_liked': is_liked,
    })


@login_required
@require_POST
def toggle_like_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    like = Like.objects.filter(user=request.user, post=post).first()

    if like:
        like.delete()
        liked = False
    else:
        Like.objects.create(user=request.user, post=post)
        liked = True

    likes_count = Like.objects.filter(post=post).count()

    return JsonResponse({
        'liked': liked,
        'likes_count': likes_count,
    })


@login_required
def chat_view(request, user_id):
    other_user = get_object_or_404(CustomUser, id=user_id)

    if other_user == request.user:
        return redirect('chat_list')

    conversation = Conversation.objects.filter(users=request.user).filter(users=other_user).first()

    if not conversation:
        conversation = Conversation.objects.create()
        conversation.users.add(request.user, other_user)

    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        if text:
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                text=text
            )
            return redirect("chat", user_id=user_id)

    conversation.messages.filter(
        is_read=False
    ).exclude(sender=request.user).update(is_read=True)

    messages = conversation.messages.select_related('sender').order_by("created_at")

    conversations = Conversation.objects.filter(users=request.user).distinct()

    chats = []
    for conv in conversations:
        user = conv.users.exclude(id=request.user.id).first()
        if not user:
            continue

        unread = conv.messages.filter(is_read=False).exclude(sender=request.user).count()

        chats.append({
            "user": user,
            "unread": unread
        })

    return render(request, "chat.html", {
        "messages": messages,
        "receiver": other_user,
        "chats": chats,
    })


@login_required
def chat_list_view(request):
    conversations = Conversation.objects.filter(users=request.user).distinct()

    chats = []
    for conv in conversations:
        user = conv.users.exclude(id=request.user.id).first()
        if not user:
            continue

        unread = conv.messages.filter(
            is_read=False
        ).exclude(sender=request.user).count()

        chats.append({
            "user": user,
            "unread": unread
        })

    return render(request, "chat_list.html", {
        "chats": chats
    })

@login_required
def user_followers_list_view(request, username):
    profile_user = get_object_or_404(CustomUser, username=username)
    query = request.GET.get('q', '').strip()

    follower_relations = Follow.objects.filter(
        following=profile_user
    ).select_related('follower').order_by('-created_at')

    users = [relation.follower for relation in follower_relations]

    if query:
        users = [
            user for user in users
            if query.lower() in user.username.lower()
            or query.lower() in (user.first_name or '').lower()
            or query.lower() in (user.last_name or '').lower()
        ]

    following_ids = set(
        Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
    )

    users_with_status = []
    for user in users:
        users_with_status.append({
            'user_obj': user,
            'is_me': user == request.user,
            'is_following': user.id in following_ids,
        })

    return render(request, 'follow_list.html', {
        'title': f"{profile_user.username}'s followers",
        'profile_user': profile_user,
        'users_with_status': users_with_status,
        'query': query,
        'list_type': 'followers',
    })


@login_required
def user_following_list_view(request, username):
    profile_user = get_object_or_404(CustomUser, username=username)
    query = request.GET.get('q', '').strip()

    following_relations = Follow.objects.filter(
        follower=profile_user
    ).select_related('following').order_by('-created_at')

    users = [relation.following for relation in following_relations]

    if query:
        users = [
            user for user in users
            if query.lower() in user.username.lower()
            or query.lower() in (user.first_name or '').lower()
            or query.lower() in (user.last_name or '').lower()
        ]

    following_ids = set(
        Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
    )

    users_with_status = []
    for user in users:
        users_with_status.append({
            'user_obj': user,
            'is_me': user == request.user,
            'is_following': user.id in following_ids,
        })

    return render(request, 'follow_list.html', {
        'title': f"{profile_user.username} follows",
        'profile_user': profile_user,
        'users_with_status': users_with_status,
        'query': query,
        'list_type': 'following',
    })


@login_required
def follow_toggle(request, username):
    target_user = get_object_or_404(CustomUser, username=username)

    if target_user == request.user:
        return redirect("profile")

    follow = Follow.objects.filter(
        follower=request.user,
        following=target_user
    ).first()

    if follow:
        follow.delete()
    else:
        Follow.objects.create(
            follower=request.user,
            following=target_user
        )

    next_url = request.GET.get('next')
    if next_url:
        return redirect(next_url)

    return redirect("user_profile", username=username)

@login_required
def send_users_view(request):
    users = CustomUser.objects.exclude(id=request.user.id).order_by('username')

    data = []
    for user in users:
        avatar_url = user.avatar.url if user.avatar else '/media/avatar.jpg'
        full_name = f"{user.first_name} {user.last_name}".strip()

        data.append({
            "id": user.id,
            "username": user.username,
            "full_name": full_name,
            "avatar": avatar_url,
        })

    return JsonResponse({"users": data})


@login_required
@require_POST
def send_post_view(request):
    try:
        data = json.loads(request.body)

        post_id = data.get("post_id")
        user_id = data.get("user_id")

        if not post_id or not user_id:
            return JsonResponse({
                "status": "error",
                "message": "post_id yoki user_id topilmadi"
            }, status=400)

        receiver = get_object_or_404(CustomUser, id=user_id)
        post = get_object_or_404(Post, id=post_id)

        if receiver == request.user:
            return JsonResponse({
                "status": "error",
                "message": "O'zingga yuborib bo'lmaydi"
            }, status=400)

        conversation = Conversation.objects.filter(
            users=request.user
        ).filter(
            users=receiver
        ).first()

        if not conversation:
            conversation = Conversation.objects.create()
            conversation.users.add(request.user, receiver)

        Message.objects.create(
        conversation=conversation,
        sender=request.user,
        text=f"POST:{post.id}"
        )

        return JsonResponse({
            "status": "ok",
            "message": "Post yuborildi"
        })

    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)
    
