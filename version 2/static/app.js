let editing = null;
const form = document.querySelector('#item-form');
const status = document.querySelector('#item-status');
const list = document.querySelector('#items');

async function request(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Ошибка запроса');
  return data;
}

function resetForm() {
  editing = null;
  form.reset();
  document.querySelector('#save').textContent = 'Создать';
  document.querySelector('#cancel').hidden = true;
}

async function refresh() {
  const items = await request('/items/');
  list.replaceChildren();
  for (const item of items) {
    const row = document.createElement('li');
    const label = document.createElement('span');
    label.textContent = item.id + '. ' + item.name + ' — ' + item.description + ' ';
    row.append(label);
    const edit = document.createElement('button');
    edit.textContent = 'Изменить';
    edit.onclick = () => {
      editing = item.id;
      document.querySelector('#name').value = item.name;
      document.querySelector('#description').value = item.description;
      document.querySelector('#save').textContent = 'Сохранить';
      document.querySelector('#cancel').hidden = false;
    };
    const remove = document.createElement('button');
    remove.textContent = 'Удалить';
    remove.onclick = async () => {
      try {
        await request('/items/' + item.id, {method: 'DELETE'});
        if (editing === item.id) resetForm();
        await refresh();
        status.textContent = 'Удалено';
      } catch (error) { status.textContent = error.message; }
    };
    row.append(edit, remove);
    list.append(row);
  }
}

form.onsubmit = async event => {
  event.preventDefault();
  try {
    await request(editing === null ? '/items/' : '/items/' + editing, {
      method: editing === null ? 'POST' : 'PUT',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({name: document.querySelector('#name').value, description: document.querySelector('#description').value})
    });
    resetForm();
    await refresh();
    status.textContent = 'Сохранено';
  } catch (error) { status.textContent = error.message; }
};
document.querySelector('#cancel').onclick = resetForm;
document.querySelector('#upload-form').onsubmit = async event => {
  event.preventDefault();
  const output = document.querySelector('#upload-status');
  try {
    const result = await request('/upload/', {method: 'POST', body: new FormData(event.target)});
    output.textContent = 'Сохранено в uploads/' + result.filename;
    event.target.reset();
  } catch (error) { output.textContent = error.message; }
};
refresh().catch(error => { status.textContent = error.message; });
