import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { api } from './api.js';
import './style.css';

const animals = {cattle:'КРС', poultry:'Птица', pigs:'Свиньи', sheep:'Овцы и козы'};
const emptyFilters = {q:'', animal:'', region:'', max_price:'', sort:''};

function ComparisonTable({feeds}) {
  return <div className="scroll"><table>
    <thead><tr><th>Показатель</th>{feeds.map(feed => <th key={feed.id}>{feed.name}</th>)}</tr></thead>
    <tbody>{[
      ['Производитель', 'producer_name'], ['Цена, ₽/кг', 'price'],
      ['Протеин, %', 'protein'], ['Состав', 'composition'],
    ].map(([label, key]) => <tr key={key}><th scope="row">{label}</th>
      {feeds.map(feed => <td key={feed.id}>{feed[key]}</td>)}</tr>)}</tbody>
  </table></div>;
}

function App() {
  const [session, setSession] = useState(null);
  const [feeds, setFeeds] = useState([]);
  const [producers, setProducers] = useState([]);
  const [filters, setFilters] = useState(emptyFilters);
  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState([]);
  const [comparison, setComparison] = useState([]);
  const [saved, setSaved] = useState([]);
  const [editing, setEditing] = useState(null);
  const [title, setTitle] = useState('');
  const [error, setError] = useState('');
  const [status, setStatus] = useState('');
  const [loading, setLoading] = useState(true);
  const [pending, setPending] = useState(false);

  useEffect(() => {
    if (error) document.querySelector('[role="alert"]')?.scrollIntoView({block: 'center'});
  }, [error]);

  async function act(action) {
    setPending(true);
    setError('');
    setStatus('');
    try { await action(); }
    catch (failure) { setError(failure.message); }
    finally { setPending(false); }
  }

  useEffect(() => {
    const controller = new AbortController();
    const options = {signal: controller.signal};
    Promise.all([api('session/', options), api('producers/', options)])
      .then(([user, allProducers]) => {setSession(user); setProducers(allProducers);})
      .catch(failure => {if (!controller.signal.aborted) setError(failure.message);});
    return () => controller.abort();
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    api('feeds/?' + query, {signal: controller.signal})
      .then(setFeeds)
      .catch(failure => {if (!controller.signal.aborted) setError(failure.message);})
      .finally(() => {if (!controller.signal.aborted) setLoading(false);});
    return () => controller.abort();
  }, [query]);

  useEffect(() => {
    if (!session?.username) {setSaved([]); return;}
    const controller = new AbortController();
    api('comparisons/', {signal: controller.signal}).then(setSaved)
      .catch(failure => {if (!controller.signal.aborted) setError(failure.message);});
    return () => controller.abort();
  }, [session]);

  function select(feed) {
    setError('');
    setComparison([]);
    setSelected(current => current.some(item => item.id === feed.id)
      ? current.filter(item => item.id !== feed.id)
      : [...current, feed]);
  }

  function applyFilters(event) {
    event.preventDefault();
    setError('');
    setQuery(new URLSearchParams(Object.entries(filters).filter(([, value]) => value)).toString());
  }

  function submitLogin(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const body = Object.fromEntries(new FormData(form));
    act(async () => {setSession(await api('session/', {method:'POST', body})); form.reset();});
  }

  function save(event) {
    event.preventDefault();
    act(async () => {
      const body = {title, feed_ids: selected.map(feed => feed.id)};
      const item = await api(editing ? 'comparisons/' + editing + '/' : 'comparisons/', {
        method: editing ? 'PATCH' : 'POST', body,
      });
      setSaved(previous => [item, ...previous.filter(record => record.id !== item.id)]);
      setEditing(item.id);
      setStatus('Сравнение сохранено');
    });
  }

  const regions = [...new Set(producers.map(producer => producer.region))].sort((a,b) => a.localeCompare(b,'ru'));
  const twoOrMore = selected.length >= 2;

  return <>
    <header><div className="wrap header">
      <div><h1>КормЭконом</h1><p>Каталог и сравнение кормов для сельского хозяйства</p></div>
      <nav><a href="#catalog">Каталог</a><a href="#producers">Производители</a><a href="#comparison">Сравнение</a>
      {session?.is_staff && <a href="/admin/">Управление каталогом</a>}</nav>
    </div></header>
    <main className="wrap">
      <section className="account" aria-label="Учётная запись">
        {session?.username ? <><span>{session.username} · {session.is_staff ? 'Администратор' : 'Пользователь'}</span>
          <button disabled={pending} onClick={() => act(async () => {
            setSession(await api('session/', {method:'DELETE'})); setSelected([]); setComparison([]); setSaved([]); setEditing(null); setTitle('');
          })}>Выйти</button></>
          : <form onSubmit={submitLogin} className="inline">
            <label>Логин<input required name="username" autoComplete="username"/></label>
            <label>Пароль<input required name="password" type="password" autoComplete="current-password"/></label>
            <button disabled={!session || pending}>Войти</button>
          </form>}
      </section>
      {error && <p className="error" role="alert">{error}</p>}
      {status && <p role="status">{status}</p>}

      <section id="catalog">
        <h2>Каталог кормов</h2>
        <form className="filters" onSubmit={applyFilters}>
          <label>Название, состав или производитель<input value={filters.q} maxLength={120}
            onChange={event => setFilters({...filters, q:event.target.value})}/></label>
          {[
            ['animal','Группа животных',Object.entries(animals),'Все группы'],
            ['region','Регион',regions.map(region => [region,region]),'Все регионы'],
            ['sort','Сортировка',[['cheap','Сначала дешевле'],['protein','Больше протеина']],'По названию'],
          ].map(([key,label,options,placeholder]) => <label key={key}>{label}<select value={filters[key]}
            onChange={event => setFilters({...filters,[key]:event.target.value})}>
            <option value="">{placeholder}</option>
            {options.map(([value,name]) => <option key={value} value={value}>{name}</option>)}
          </select></label>)}
          <label>Максимальная цена<input type="number" min="1" max="2147483647" value={filters.max_price}
            onChange={event => setFilters({...filters,max_price:event.target.value})}/></label>
          <button>Применить</button>
          <button type="button" className="secondary" onClick={() => {setFilters(emptyFilters);setQuery('');setError('');}}>Сбросить</button>
        </form>
        {loading ? <p role="status">Загружаем каталог…</p> : !feeds.length ? <p>Корма по этим условиям не найдены.</p> :
          <div className="grid">{feeds.map(feed => {
            const checked = selected.some(item => item.id === feed.id);
            return <article className="card" key={feed.id}>
              <small>{feed.animal_label}</small><h3>{feed.name}</h3>
              <p><a href={'#producer-' + feed.producer}>{feed.producer_name}</a> · {feed.region}</p>
              <p className="metrics"><strong>{feed.price} ₽/кг</strong><span>Протеин {feed.protein}%</span></p>
              <details><summary>Состав</summary><p>{feed.composition}</p></details>
              <button type="button" className="secondary" aria-pressed={checked}
                disabled={!checked && selected.length === 3}
                onClick={() => select(feed)}>{checked ? 'Убрать из сравнения' : 'Добавить к сравнению'}</button>
            </article>;
          })}</div>}
      </section>

      <section id="comparison">
        <h2>Сравнение</h2>
        <p>Выберите 2–3 корма для одной группы животных.</p>
        <div className="inline">{selected.map(feed => <button className="secondary" key={feed.id}
          onClick={() => select(feed)}>Убрать «{feed.name}»</button>)}</div>
        <button disabled={pending || !twoOrMore} onClick={() => act(async () => {
          setComparison(await api('preview/', {method:'POST', body:{feed_ids:selected.map(feed => feed.id)}}));
        })}>Сравнить</button>
        {comparison.length > 0 && <ComparisonTable feeds={comparison}/>}
        {session?.username && <>
          <form onSubmit={save} className="inline">
            <label>Название подборки<input required maxLength={100} value={title} onChange={event => setTitle(event.target.value)}/></label>
            <button disabled={pending || !twoOrMore}>{editing ? 'Сохранить изменения' : 'Сохранить подборку'}</button>
            {editing && <button type="button" className="secondary" onClick={() => {setEditing(null);setTitle('');}}>Новая подборка</button>}
          </form>
          <h3>Мои подборки</h3>
          {!saved.length && <p>Сохранённых подборок пока нет.</p>}
          <ul className="saved">{saved.map(item => <li key={item.id}>
            <strong>{item.title}</strong><span>{item.feeds.map(feed => feed.name).join(', ')}</span>
            <button disabled={pending} className="secondary" onClick={() => {
              setSelected(item.feeds);setTitle(item.title);setEditing(item.id);setComparison(item.feeds);
            }}>Открыть и изменить</button>
            <button disabled={pending} className="secondary" onClick={() => act(async () => {
              await api('comparisons/' + item.id + '/', {method:'DELETE'});
              setSaved(previous => previous.filter(record => record.id !== item.id));
              if (editing === item.id) {setEditing(null);setTitle('');}
              setStatus('Подборка удалена');
            })}>Удалить</button>
          </li>)}</ul>
        </>}
      </section>
      <section id="producers"><h2>Производители</h2><div className="grid">
        {producers.map(producer => <article id={'producer-' + producer.id} className="card" key={producer.id}>
          <h3>{producer.name}</h3><small>{producer.region}</small><p>{producer.description}</p>
          {producer.site && <a href={producer.site}>Сайт производителя</a>}
        </article>)}
      </div></section>
    </main>
  </>;
}

createRoot(document.getElementById('root')).render(<App/>);
