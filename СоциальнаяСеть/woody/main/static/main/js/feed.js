// Открытие/закрытие модального окна создания поста
function openCreatePostModal() {
    document.getElementById('createPostModal').style.display = 'flex';
}

function closeCreatePostModal() {
    document.getElementById('createPostModal').style.display = 'none';
}

// Закрытие модального окна при клике вне его
window.onclick = function(event) {
    const modal = document.getElementById('createPostModal');
    if (event.target === modal) {
        closeCreatePostModal();
    }
};

// Лайк поста
function likePost(postId) {
    const btn = document.querySelector(`.post-card[data-post-id="${postId}"] .like-btn`);
    const countSpan = document.querySelector(`.post-card[data-post-id="${postId}"] .likes-count`);
    
    // Визуальная обратная связь
    btn.classList.toggle('liked');
    
    // AJAX запрос
    fetch(`/post/${postId}/like/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({})
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return response.json();
    })
    .then(data => {
        if (countSpan && data.likes_count !== undefined) {
            countSpan.textContent = `${data.likes_count} лайков`;
        }
        
        // Если сервер вернул статус лайка, обновляем визуально
        if (data.is_liked !== undefined) {
            if (data.is_liked) {
                btn.classList.add('liked');
            } else {
                btn.classList.remove('liked');
            }
        }
    })
    .catch(error => {
        console.error('Error:', error);
        // Откатываем визуальное изменение при ошибке
        btn.classList.toggle('liked');
    });
}

// Фокус на поле комментария
function focusComment(postId) {
    const input = document.querySelector(`.post-card[data-post-id="${postId}"] .comment-input`);
    if (input) {
        input.focus();
    }
}

// Отправка комментария (обработчик для всех форм)
document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.comment-form').forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const postId = this.dataset.postId;
            const input = this.querySelector('.comment-input');
            const commentText = input.value.trim();
            
            if (!commentText) {
                input.focus();
                return;
            }
            
            // Блокируем форму во время отправки
            const submitBtn = this.querySelector('.comment-submit');
            const originalText = submitBtn.textContent;
            submitBtn.textContent = 'Отправка...';
            submitBtn.disabled = true;
            
            // AJAX запрос
            fetch(`/post/${postId}/comment/`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: `text=${encodeURIComponent(commentText)}`
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                return response.json();
            })
            .then(data => {
                if (data.success) {
                    // Добавляем комментарий в список
                    const commentsList = this.closest('.post-comments').querySelector('.comments-list');
                    const newComment = document.createElement('div');
                    newComment.className = 'comment';
                    
                    // Создаем HTML для нового комментария
                    let avatarHTML;
                    if (data.avatar_url) {
                        avatarHTML = `<img src="${data.avatar_url}" alt="Аватар" class="comment-avatar">`;
                    } else {
                        avatarHTML = `<div class="default-avatar tiny">${data.username.charAt(0).toUpperCase()}</div>`;
                    }
                    
                    newComment.innerHTML = `
                        ${avatarHTML}
                        <div class="comment-content">
                            <strong>${data.username}</strong>
                            <p>${commentText}</p>
                        </div>
                    `;
                    
                    commentsList.appendChild(newComment);
                    
                    // Очищаем поле ввода
                    input.value = '';
                    
                    // Обновляем счетчик комментариев
                    const countSpan = document.querySelector(`.post-card[data-post-id="${postId}"] .comments-count`);
                    if (countSpan) {
                        const currentText = countSpan.textContent;
                        const currentNumber = parseInt(currentText);
                        if (!isNaN(currentNumber)) {
                            countSpan.textContent = `${currentNumber + 1} комментариев`;
                        } else {
                            countSpan.textContent = '1 комментарий';
                        }
                    }
                    
                    // Показываем уведомление
                    showNotification('Комментарий добавлен!');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showNotification('Ошибка при отправке комментария', 'error');
            })
            .finally(() => {
                // Восстанавливаем кнопку
                submitBtn.textContent = originalText;
                submitBtn.disabled = false;
            });
        });
    });
    
    // Обработка отправки поста через модальное окно
    const createPostForm = document.getElementById('createPostForm');
    if (createPostForm) {
        createPostForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const textarea = this.querySelector('.post-textarea');
            const content = textarea.value.trim();
            
            if (!content) {
                alert('Введите текст поста');
                textarea.focus();
                return;
            }
            
            // Отправка формы обычным способом (перезагрузка страницы)
            this.submit();
        });
    }
});

// Поделиться постом
function sharePost(postId) {
    if (navigator.share) {
        navigator.share({
            title: 'Посмотрите этот пост',
            text: 'Интересный пост в социальной сети',
            url: `${window.location.origin}/post/${postId}/`
        })
        .then(() => {
            showNotification('Поделились успешно!');
        })
        .catch((error) => {
            console.log('Ошибка при шаринге:', error);
        });
    } else {
        // Fallback для старых браузеров
        const shareUrl = `${window.location.origin}/post/${postId}/`;
        navigator.clipboard.writeText(shareUrl)
            .then(() => {
                showNotification('Ссылка скопирована в буфер обмена!');
            })
            .catch(() => {
                // Если clipboard не поддерживается
                prompt('Скопируйте ссылку:', shareUrl);
            });
    }
}

// Показать уведомление
function showNotification(message, type = 'success') {
    // Создаем элемент уведомления
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    // Стили для уведомления
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 12px 20px;
        background: ${type === 'error' ? '#ff4444' : '#4CAF50'};
        color: white;
        border-radius: 5px;
        z-index: 10000;
        animation: slideIn 0.3s ease-out;
    `;
    
    // Добавляем в body
    document.body.appendChild(notification);
    
    // Удаляем через 3 секунды
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

// Вспомогательная функция для получения CSRF токена
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Бесконечный скролл
let isLoading = false;
let currentPage = 1;
let hasMorePages = true;

// Проверяем, есть ли пагинация на странице
const pagination = document.querySelector('.pagination');
if (pagination) {
    window.addEventListener('scroll', function() {
        if (isLoading || !hasMorePages) return;
        
        const scrollPosition = window.innerHeight + window.scrollY;
        const pageHeight = document.documentElement.offsetHeight;
        
        // Загружаем следующую страницу за 200px до конца
        if (scrollPosition >= pageHeight - 200) {
            loadMorePosts();
        }
    });
}

function loadMorePosts() {
    isLoading = true;
    currentPage++;
    
    // Показываем индикатор загрузки
    const loadingIndicator = document.createElement('div');
    loadingIndicator.className = 'loading-indicator';
    loadingIndicator.innerHTML = '<div class="spinner"></div><span>Загрузка...</span>';
    loadingIndicator.style.cssText = `
        text-align: center;
        padding: 20px;
        color: #666;
    `;
    
    const postsList = document.querySelector('.posts-list');
    postsList.appendChild(loadingIndicator);
    
    fetch(`/feed/?page=${currentPage}`)
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.text();
        })
        .then(html => {
            // Парсим HTML ответа
            const parser = new DOMParser();
            const doc = parser.parseFromString(html, 'text/html');
            const newPosts = doc.querySelector('.posts-list');
            
            if (newPosts) {
                // Удаляем индикатор загрузки
                loadingIndicator.remove();
                
                // Добавляем новые посты
                const newPostsHTML = newPosts.innerHTML;
                if (newPostsHTML.trim() === '') {
                    hasMorePages = false;
                    showNotification('Все посты загружены');
                } else {
                    postsList.innerHTML += newPostsHTML;
                    
                    // Привязываем обработчики к новым формам
                    doc.querySelectorAll('.comment-form').forEach(form => {
                        form.addEventListener('submit', handleCommentSubmit);
                    });
                }
            } else {
                hasMorePages = false;
                loadingIndicator.innerHTML = '<span>Больше постов нет</span>';
            }
        })
        .catch(error => {
            console.error('Error loading more posts:', error);
            loadingIndicator.innerHTML = '<span>Ошибка загрузки</span>';
            hasMorePages = false;
        })
        .finally(() => {
            isLoading = false;
            setTimeout(() => {
                if (loadingIndicator.parentNode) {
                    loadingIndicator.remove();
                }
            }, 2000);
        });
}

// Обработчик отправки комментария (для переиспользования)
function handleCommentSubmit(e) {
    e.preventDefault();
    
    const form = e.target;
    const postId = form.dataset.postId;
    const input = form.querySelector('.comment-input');
    const commentText = input.value.trim();
    
    if (!commentText) {
        input.focus();
        return;
    }
    
    // Копируем логику из основного обработчика
    const submitBtn = form.querySelector('.comment-submit');
    const originalText = submitBtn.textContent;
    submitBtn.textContent = 'Отправка...';
    submitBtn.disabled = true;
    
    fetch(`/post/${postId}/comment/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: `text=${encodeURIComponent(commentText)}`
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Добавляем комментарий
            const commentsList = form.closest('.post-comments').querySelector('.comments-list');
            const newComment = document.createElement('div');
            newComment.className = 'comment';
            
            let avatarHTML;
            if (data.avatar_url) {
                avatarHTML = `<img src="${data.avatar_url}" alt="Аватар" class="comment-avatar">`;
            } else {
                avatarHTML = `<div class="default-avatar tiny">${data.username.charAt(0).toUpperCase()}</div>`;
            }
            
            newComment.innerHTML = `
                ${avatarHTML}
                <div class="comment-content">
                    <strong>${data.username}</strong>
                    <p>${commentText}</p>
                </div>
            `;
            
            commentsList.appendChild(newComment);
            input.value = '';
            
            // Обновляем счетчик
            const countSpan = form.closest('.post-card').querySelector('.comments-count');
            if (countSpan) {
                const currentNumber = parseInt(countSpan.textContent) || 0;
                countSpan.textContent = `${currentNumber + 1} комментариев`;
            }
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Ошибка при отправке комментария', 'error');
    })
    .finally(() => {
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
    });
}

// Анимации для CSS
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .spinner {
        border: 3px solid #f3f3f3;
        border-top: 3px solid #1877f2;
        border-radius: 50%;
        width: 20px;
        height: 20px;
        animation: spin 1s linear infinite;
        display: inline-block;
        margin-right: 10px;
        vertical-align: middle;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
`;
document.head.appendChild(style);

// Меню поста (еще не реализовано, но можно добавить)
function togglePostMenu(postId) {
    const menuBtn = document.querySelector(`.post-card[data-post-id="${postId}"] .post-menu-btn`);
    // В будущем можно добавить выпадающее меню
    console.log('Меню поста', postId);
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    console.log('Лента загружена');
    
    // Добавляем обработчики на все кнопки меню поста
    document.querySelectorAll('.post-menu-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const postCard = this.closest('.post-card');
            const postId = postCard.dataset.postId;
            togglePostMenu(postId);
        });
    });
});