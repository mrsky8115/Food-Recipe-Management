function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    document.cookie.split(';').forEach(cookie => {
      cookie = cookie.trim();
      if (cookie.startsWith(name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
      }
    });
  }
  return cookieValue;
}
const csrftoken = getCookie('csrftoken');
const API_BASE = '/api/';

// ----------- Detail page delete button -----------
document.addEventListener('DOMContentLoaded', function() {
  const deleteBtn = document.getElementById('deleteBtn');
  if (deleteBtn) {
    deleteBtn.addEventListener('click', function() {
      const recipeId = this.dataset.id;
      if (!confirm("Are you sure you want to delete this recipe?")) return;

      fetch(API_BASE + 'recipes/' + recipeId + '/', {
        method: 'DELETE',
        headers: { 'X-CSRFToken': csrftoken },
        credentials: 'same-origin'
      })
      .then(res => {
        if (res.status === 204) {
          alert('Recipe deleted successfully');
          window.location.href = '/';  // Delete ke baad homepage ya recipe list pe redirect kar do
        } else if (res.status === 403) {
          alert('You are not allowed to delete this recipe');
        } else {
          alert('Error deleting recipe');
        }
      })
      .catch(err => {
        console.error('Delete error:', err);
        alert('Error deleting recipe');
      });
    });
  }
});

// ----------- My Recipes page delete buttons -----------
if (document.getElementById('myRecipeList')) {
  fetch(API_BASE + 'my-recipes/', {
    method: 'GET',
    credentials: 'same-origin',
    headers: { 'X-CSRFToken': csrftoken }
  })
  .then(res => {
    if (res.status === 401) {
      window.location.href = '/login/';
      return [];
    }
    return res.json();
  })
  .then(data => {
    const container = document.getElementById('myRecipeList');
    container.innerHTML = '';
    if (!data || data.length === 0) {
      container.innerHTML = '<p>No recipes yet. <a href="/add/">Add one</a>.</p>';
      return;
    }
    data.forEach(r => {
      const col = document.createElement('div');
      col.className = 'col-md-4';
      col.innerHTML = `
        <div class="card h-100">
          ${r.image ? `<img src="${r.image}" class="card-img-top" style="height:200px;object-fit:cover;">` : ''}
          <div class="card-body d-flex flex-column">
            <h5 class="card-title">${r.title}</h5>
            <p class="card-text text-truncate">${r.description || ''}</p>
            <div class="mt-auto d-flex gap-2">
              <a href="/detail/${r.id}/" class="btn btn-sm btn-primary">View</a>
              <a href="/edit/${r.id}/" class="btn btn-sm btn-outline-secondary">Edit</a>
              <button class="btn btn-sm btn-danger js-delete" data-id="${r.id}">Delete</button>
            </div>
          </div>
        </div>
      `;
      container.appendChild(col);
    });

    // Delegate delete click event inside myRecipeList container
    container.addEventListener('click', function(e) {
      if (e.target && e.target.classList.contains('js-delete')) {
        const id = e.target.dataset.id;
        if (!confirm('Are you sure you want to delete this recipe?')) return;

        fetch(API_BASE + 'recipes/' + id + '/', {
          method: 'DELETE',
          credentials: 'same-origin',
          headers: { 'X-CSRFToken': csrftoken }
        })
        .then(res => {
          if (res.status === 204) {
            e.target.closest('.col-md-4').remove();
            alert('Recipe deleted successfully');
          } else if (res.status === 403) {
            alert('You are not allowed to delete this recipe');
          } else {
            alert('Error deleting recipe');
          }
        })
        .catch(err => {
          console.error('Delete error:', err);
          alert('Error deleting recipe');
        });
      }
    });
  })
  .catch(err => {
    console.error('My recipes error:', err);
  });
}
