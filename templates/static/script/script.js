document.addEventListener('DOMContentLoaded', () => {
    const feedContainer = document.getElementById('feed');
    const paginationContainer = document.getElementById('pagination');

    async function loadPage(pageNumber) {
        try {
            const response = await fetch(`/api/posts_page?page=${pageNumber}`);
            const data = await response.json();

            if (data.status !== 'SUCCESS') {
                feedContainer.innerHTML = '<p class="load-error">Failed to load posts.</p>';
                return;
            }

            feedContainer.innerHTML = data.posts_html;
            attachReactionListListeners();
            renderPagination(data.current_page, data.total_pages);
        } catch (error) {
            feedContainer.innerHTML = '<p class="load-error">Failed to load posts.</p>';
        }
    }

    function renderPagination(currentPage, totalPages) {
        paginationContainer.innerHTML = '';

        const previousButton = document.createElement('button');
        previousButton.textContent = '<';
        previousButton.className = 'page-btn';
        previousButton.type = 'button';
        previousButton.disabled = currentPage <= 1;
        previousButton.addEventListener('click', () => {
            loadPage(currentPage - 1);
        });
        paginationContainer.appendChild(previousButton);

        const currentPageButton = document.createElement('button');
        currentPageButton.textContent = currentPage;
        currentPageButton.className = 'page-btn active';
        currentPageButton.type = 'button';
        paginationContainer.appendChild(currentPageButton);

        const nextButton = document.createElement('button');
        nextButton.textContent = '>';
        nextButton.className = 'page-btn';
        nextButton.type = 'button';
        nextButton.disabled = currentPage >= totalPages;
        nextButton.addEventListener('click', () => {
            loadPage(currentPage + 1);
        });
        paginationContainer.appendChild(nextButton);
    }

    function attachReactionListListeners() {
        const reactionListButtons = document.querySelectorAll('.reaction-list-btn');

        reactionListButtons.forEach((button) => {
            button.addEventListener('click', async () => {
                const postCard = button.closest('.post');
                const postId = postCard ? postCard.dataset.postId : null;
                const reactionStatus = button.dataset.reaction;
                const listContainer = postCard ? postCard.querySelector('.reaction-list-container') : null;

                if (!postId || !reactionStatus || !listContainer) {
                    return;
                }

                const isAlreadyVisible = !listContainer.classList.contains('hidden');
                const isSameReaction = listContainer.dataset.activeReaction === reactionStatus;

                hideAllReactionLists();

                if (isAlreadyVisible && isSameReaction) {
                    return;
                }

                listContainer.classList.remove('hidden');
                listContainer.dataset.activeReaction = reactionStatus;
                listContainer.querySelector('.reaction-list-content').textContent = 'Loading...';

                try {
                    const response = await fetch(`/api/reactions/${postId}/${reactionStatus}`);
                    const data = await response.json();

                    if (data.status !== 'SUCCESS') {
                        listContainer.querySelector('.reaction-list-content').textContent = 'Failed to load users.';
                        return;
                    }

                    if (data.users.length === 0) {
                        listContainer.querySelector('.reaction-list-content').textContent = 'No users found.';
                        return;
                    }

                    listContainer.querySelector('.reaction-list-content').textContent = data.users.join(', ');
                } catch (error) {
                    listContainer.querySelector('.reaction-list-content').textContent = 'Failed to load users.';
                }
            });
        });
    }

    function hideAllReactionLists() {
        const reactionListContainers = document.querySelectorAll('.reaction-list-container');
        reactionListContainers.forEach((container) => {
            container.classList.add('hidden');
            container.dataset.activeReaction = '';
        });
    }

    loadPage(1);
});
