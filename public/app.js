document.addEventListener('DOMContentLoaded', () => {
    const grid = document.getElementById('articles-grid');
    const refreshBtn = document.getElementById('refresh-btn');
    const favCountSpan = document.getElementById('fav-count');

    // Parse existing favorites or empty array
    let favorites = JSON.parse(localStorage.getItem('techPulseFavorites')) || [];

    // Update count immediately on load
    updateFavCount();

    function updateFavCount() {
        if (favCountSpan) {
            favCountSpan.textContent = favorites.length;
        }
    }

    const DATA_URL = 'https://vithyaalshaer--tech-pulse-news-scraper-get-articles-api.modal.run';

    async function fetchArticles() {
        grid.innerHTML = `
            <div class="loading-state">
                <div class="spinner"></div>
                <p>正在拉取最新情报...</p>
            </div>
        `;

        try {
            // Append a timestamp to prevent aggressive caching
            const response = await fetch(`${DATA_URL}?t=${new Date().getTime()}`);

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const articles = await response.json();
            renderArticles(articles);

        } catch (error) {
            console.error("Failed to fetch articles:", error);
            grid.innerHTML = `
                <div class="loading-state">
                    <p style="color: #ff4444;">数据连接映射错误。Python 数据源抓取脚本运行了吗？</p>
                    <p style="font-size: 12px; margin-top: 8px; color: var(--text-secondary);">${error.message}</p>
                    <p style="font-size: 12px; margin-top: 8px; color: var(--text-secondary);">提示: 浏览器安全策略阻止直接通过本地路径读取 JSON 文件，建议开启本地服务器 (如 <code>python -m http.server</code>)</p>
                </div>
            `;
        }
    }

    function formatTimeAgo(isoString) {
        const date = new Date(isoString);
        const now = new Date();
        const seconds = Math.floor((now - date) / 1000);

        let interval = seconds / 3600;
        if (interval > 1) {
            return Math.floor(interval) + ' 小时前';
        }
        interval = seconds / 60;
        if (interval > 1) {
            return Math.floor(interval) + ' 分钟前';
        }
        return Math.floor(seconds) + ' 秒前';
    }

    function renderArticles(articles) {
        if (!articles || articles.length === 0) {
            grid.innerHTML = `
                <div class="loading-state">
                    <p>过去 24 小时内未发现新情报。</p>
                </div>
            `;
            return;
        }

        grid.innerHTML = '';

        articles.forEach((article, index) => {
            const isFav = favorites.some(f => f.id === article.id);
            // Calculate an animation delay so they cascade in
            const delay = Math.min(index * 0.1, 1.5);

            const card = document.createElement('div');
            card.className = 'article-card';
            card.style.animationDelay = `${delay}s`;

            // If it's a HackerNews dummy text, clean it up slightly or hide it if it's too long
            let summary = article.summary || '暂无内容摘要。';
            if (summary.length > 150) {
                summary = summary.substring(0, 150) + '...';
            }

            card.innerHTML = `
                <div class="card-image-wrap">
                    <img src="${article.image_url}" alt="Article Cover" class="card-image" loading="lazy" onerror="this.onerror=null; this.src='https://placehold.co/800x600/111111/FFB400?text=Tech+Pulse';">
                </div>
                <div class="card-content">
                    <div class="card-meta">
                        <span class="card-source">${article.publisher}</span>
                        <span class="card-time">${formatTimeAgo(article.published_at)}</span>
                    </div>
                    <h2 class="card-title">${article.title}</h2>
                    <p class="card-summary">${summary}</p>
                    <div class="card-footer">
                        <a href="${article.url}" target="_blank" rel="noopener noreferrer" class="read-more">
                            阅读全文
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <line x1="5" y1="12" x2="19" y2="12"></line>
                                <polyline points="12 5 19 12 12 19"></polyline>
                            </svg>
                        </a>
                        <button class="favorite-btn ${isFav ? 'active' : ''}" aria-label="Favorite" data-id="${article.id}">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>
                            </svg>
                        </button>
                    </div>
                </div>
            `;

            // Add favorite logic
            const favBtn = card.querySelector('.favorite-btn');
            favBtn.addEventListener('click', (e) => {
                e.preventDefault();
                e.stopPropagation();

                const existingIndex = favorites.findIndex(fav => fav.id === article.id);
                if (existingIndex > -1) {
                    favorites.splice(existingIndex, 1);
                    favBtn.classList.remove('active');
                } else {
                    favorites.push(article);
                    favBtn.classList.add('active');
                }

                localStorage.setItem('techPulseFavorites', JSON.stringify(favorites));
                updateFavCount();
            });

            grid.appendChild(card);
        });
    }

    // Initial load
    fetchArticles();

    // Bind refresh
    refreshBtn.addEventListener('click', (e) => {
        e.preventDefault();

        // Add a rotating animation to the icon
        const svg = refreshBtn.querySelector('svg');
        svg.style.transition = 'transform 0.5s ease';
        svg.style.transform = 'rotate(180deg)';

        fetchArticles().then(() => {
            setTimeout(() => {
                svg.style.transition = 'none';
                svg.style.transform = 'rotate(0deg)';
            }, 500);
        });
    });
});
