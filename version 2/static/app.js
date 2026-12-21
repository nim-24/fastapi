let editing = null;
const form = document.querySelector('#item-form');
const status = document.querySelector('#status');

async function request(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Ошибка запроса');
  return data;
}

function json(method, data) {
  return {method, headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)};
}

document.querySelector('#user-form').onsubmit = async event => {
  event.preventDefault();
  try {
    const user = await request('/users/', json('POST', {name: new FormData(event.target).get('name'), items: []}));
    location.href = '/?user_id=' + user.id;
  } catch (error) { status.textContent = error.message; }
};

if (form) {
  const nameInput = document.querySelector('#name');
  const description = document.querySelector('#description');
  document.querySelector('#cancel').onclick = () => {
    editing = null;
    form.reset();
    document.querySelector('#save').textContent = 'Создать';
    document.querySelector('#cancel').hidden = true;
  };
  document.querySelector('#items').onclick = async event => {
    const row = event.target.closest('li[data-id]');
    if (!row) return;
    try {
      if (event.target.classList.contains('edit')) {
        const item = await request('/items/' + row.dataset.id);
        editing = item.id;
        nameInput.value = item.name;
        description.value = item.description;
        document.querySelector('#save').textContent = 'Сохранить';
        document.querySelector('#cancel').hidden = false;
      } else if (event.target.classList.contains('remove')) {
        await request('/items/' + row.dataset.id, {method: 'DELETE'});
        location.reload();
      }
    } catch (error) { status.textContent = error.message; }
  };
  form.onsubmit = async event => {
    event.preventDefault();
    try {
      const data = {name: nameInput.value, description: description.value};
      if (editing === null) {
        await request('/users/' + form.dataset.userId + '/items/', json('POST', data));
      } else {
        await request('/items/' + editing, json('PUT', data));
      }
      location.reload();
    } catch (error) { status.textContent = error.message; }
  };
}

document.querySelector('#upload-form').onsubmit = async event => {
  event.preventDefault();
  const uploadForm = event.target;
  try {
    const result = await request('/upload/', {method: 'POST', body: new FormData(uploadForm)});
    status.textContent = 'Сохранено в uploads/' + result.filename;
    uploadForm.reset();
  } catch (error) { status.textContent = error.message; }
};
