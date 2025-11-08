import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import json
import os

# Configuração da Aplicação
app = Flask(__name__)
app.secret_key = 'super_secret_key_for_session' # Chave secreta para sessões
DATABASE = 'casamento.db'

# --- Funções de Banco de Dados ---

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row # Permite aceder a colunas por nome
    return db

def init_db():
    with app.app_context():
        db = get_db()
        with app.open_resource('schema.sql', mode='r') as f:
            db.cursor().executescript(f.read())
        db.commit()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

# --- Modelos de Dados Mock ---

# Simulação de planos de assinatura
PLANS = {
    'basic': {'name': 'Basic', 'price': 'Grátis', 'features': ['Site Personalizado', 'RSVP Online', 'Lista de Presentes Mock'], 'limitations': '1 tema, 5 fotos'},
    'classic': {'name': 'Classic', 'price': 'R$ 99,90', 'features': ['Tudo do Basic', 'Mais Temas', 'Álbum Compartilhado', 'Notificações'], 'limitations': '10 fotos'},
    'black': {'name': 'Black', 'price': 'R$ 199,90', 'features': ['Tudo do Classic', 'Domínio Personalizado Mock', 'Fotos Ilimitadas', 'Suporte VIP'], 'limitations': 'Nenhuma'}
}

# Simulação de Temas
THEMES = {
    'modern': {'name': 'Moderno', 'colors': 'Azul e Branco', 'font': 'Sans-serif'},
    'rustic': {'name': 'Rústico', 'colors': 'Verde e Castanho', 'font': 'Serif'},
    'premium': {'name': 'Premium (Black Only)', 'colors': 'Dourado e Preto', 'font': 'Script'}
}

# --- Rotas de Autenticação ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
        
        if user is None:
            error = 'Credenciais Inválidas.'
        else:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('dashboard'))
            
    return render_template('login.html', error=error)

@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        site_url = request.form['site_url']
        
        db = get_db()
        existing_user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        
        if existing_user:
            error = 'Nome de utilizador já existe.'
        else:
            # Novo utilizador começa com o plano 'basic'
            db.execute('INSERT INTO users (username, password, site_url, plan) VALUES (?, ?, ?, ?)', 
                       (username, password, site_url, 'basic'))
            db.commit()
            
            # Criar dados iniciais do site
            user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
            db.execute('INSERT INTO site_data (user_id, title, story, theme) VALUES (?, ?, ?, ?)', 
                       (user['id'], f'Casamento de {username}', 'A nossa história...', 'modern'))
            db.commit()
            
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('dashboard'))
            
    return render_template('register.html', error=error)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect(url_for('index'))

# --- Rotas Principais ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    db = get_db()
    
    # Obter dados do utilizador e do site
    user = db.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    site_data = db.execute('SELECT * FROM site_data WHERE user_id = ?', (user_id,)).fetchone()
    
    # Obter dados de RSVP
    rsvps = db.execute('SELECT * FROM rsvps WHERE user_id = ?', (user_id,)).fetchall()
    confirmados = len([r for r in rsvps if r['status'] == 'Confirmado'])
    pendentes = len([r for r in rsvps if r['status'] == 'Pendente'])
    
    # Obter dados da Lista de Presentes
    gifts = db.execute('SELECT * FROM gifts WHERE user_id = ?', (user_id,)).fetchall()
    total_arrecadado = sum(g['value'] for g in gifts)
    
    # Obter plano atual
    current_plan = PLANS.get(user['plan'], PLANS['basic'])
    
    context = {
        'user': user,
        'site_data': site_data,
        'confirmados': confirmados,
        'pendentes': pendentes,
        'total_arrecadado': total_arrecadado,
        'current_plan': current_plan,
        'site_link': url_for('site_view', site_url=user['site_url'], _external=True)
    }
    
    return render_template('dashboard.html', **context)

# --- Rotas de Personalização do Site ---

@app.route('/dashboard/personalizar', methods=['GET', 'POST'])
def customize_site():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    site_data = db.execute('SELECT * FROM site_data WHERE user_id = ?', (user_id,)).fetchone()
    
    available_themes = THEMES
    
    if request.method == 'POST':
        site_data_update = {
            'title': request.form.get('title'),
            'story': request.form.get('story'),
            'theme': request.form.get('theme'),
            'map_embed': request.form.get('map_embed'),
            'playlist_embed': request.form.get('playlist_embed')
        }
        
        # Validação de tema para plano 'black'
        if site_data_update['theme'] == 'premium' and user['plan'] != 'black':
            error = 'O tema Premium requer o plano Black.'
            return render_template('customize.html', site_data=site_data, themes=available_themes, error=error)
            
        db.execute('UPDATE site_data SET title = ?, story = ?, theme = ?, map_embed = ?, playlist_embed = ? WHERE user_id = ?',
                   (site_data_update['title'], site_data_update['story'], site_data_update['theme'], 
                    site_data_update['map_embed'], site_data_update['playlist_embed'], user_id))
        db.commit()
        return redirect(url_for('dashboard'))
        
    return render_template('customize.html', site_data=site_data, themes=available_themes)

# --- Rotas de RSVP ---

@app.route('/dashboard/rsvps')
def rsvp_management():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    db = get_db()
    rsvps = db.execute('SELECT * FROM rsvps WHERE user_id = ?', (user_id,)).fetchall()
    
    return render_template('rsvp_management.html', rsvps=rsvps)

@app.route('/api/rsvp/add', methods=['POST'])
def api_rsvp_add():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Não autenticado'}), 401
        
    user_id = session['user_id']
    data = request.get_json()
    
    db = get_db()
    db.execute('INSERT INTO rsvps (user_id, name, guests, status, event) VALUES (?, ?, ?, ?, ?)',
               (user_id, data['name'], data['guests'], 'Pendente', data['event']))
    db.commit()
    
    return jsonify({'success': True, 'message': 'Convidado adicionado com sucesso.'})

# --- Rotas de Lista de Presentes ---

@app.route('/dashboard/gifts')
def gift_management():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    db = get_db()
    gifts = db.execute('SELECT * FROM gifts WHERE user_id = ?', (user_id,)).fetchall()
    total_arrecadado = sum(g['value'] for g in gifts)
    
    suggested_items = [
        {'name': 'Cota para a Lua de Mel', 'value': 500.00},
        {'name': 'Eletrodoméstico Novo', 'value': 350.00},
        {'name': 'Jantar Romântico', 'value': 150.00}
    ]
    
    return render_template('gift_management.html', gifts=gifts, total_arrecadado=total_arrecadado, suggested_items=suggested_items)

# --- Rotas de Visualização do Site do Casal ---

@app.route('/<site_url>')
def site_view(site_url):
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE site_url = ?', (site_url,)).fetchone()
    
    if user is None:
        return render_template('404.html'), 404
        
    site_data = db.execute('SELECT * FROM site_data WHERE user_id = ?', (user['id'],)).fetchone()
    
    # Obter fotos do álbum
    photos = db.execute('SELECT * FROM photos WHERE user_id = ?', (user['id'],)).fetchall()
    
    # Obter mensagens
    messages = db.execute('SELECT * FROM messages WHERE user_id = ?', (user['id'],)).fetchall()
    
    context = {
        'user': user,
        'site_data': site_data,
        'theme_data': THEMES.get(site_data['theme'], THEMES['modern']),
        'photos': photos,
        'messages': messages
    }
    
    return render_template('site_view.html', **context)

# --- API para RSVP de Convidados ---

@app.route('/<site_url>/rsvp', methods=['POST'])
def guest_rsvp(site_url):
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE site_url = ?', (site_url,)).fetchone()
    
    if user is None:
        return jsonify({'success': False, 'message': 'Site não encontrado'}), 404
        
    name = request.form['name']
    guests = request.form['guests']
    status = request.form['status'] # 'Confirmado' ou 'Não Confirmado'
    
    # Simulação de atualização em tempo real (AJAX Polling Mock)
    # Na vida real, isto seria uma atualização no DB e o dashboard faria polling
    
    # Verificar se o convidado já existe (simplesmente pelo nome)
    existing_rsvp = db.execute('SELECT * FROM rsvps WHERE user_id = ? AND name = ?', (user['id'], name)).fetchone()
    
    if existing_rsvp:
        db.execute('UPDATE rsvps SET status = ?, guests = ? WHERE id = ?', (status, guests, existing_rsvp['id']))
    else:
        # Se não existir, adiciona como um novo convidado
        db.execute('INSERT INTO rsvps (user_id, name, guests, status, event) VALUES (?, ?, ?, ?, ?)',
                   (user['id'], name, guests, status, 'Casamento Principal'))
                   
    db.commit()
    
    return redirect(url_for('site_view', site_url=site_url))

# --- API para Doação de Presentes (Mock) ---

def calculate_fee(value):
    # Simulação de taxas regressivas mock
    if value < 100:
        return value * 0.0389 # 3.89%
    elif value < 500:
        return value * 0.025 # 2.5%
    else:
        return value * 0.01 # 1%

@app.route('/<site_url>/donate', methods=['POST'])
def guest_donate(site_url):
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE site_url = ?', (site_url,)).fetchone()
    
    if user is None:
        return jsonify({'success': False, 'message': 'Site não encontrado'}), 404
        
    donor_name = request.form['donor_name']
    gift_value = float(request.form['gift_value'])
    gift_message = request.form['gift_message']
    
    fee = calculate_fee(gift_value)
    net_value = gift_value - fee
    
    # Mock: Registar no DB sem pagamento real
    db.execute('INSERT INTO gifts (user_id, donor_name, value, fee, net_value, message) VALUES (?, ?, ?, ?, ?, ?)',
               (user['id'], donor_name, gift_value, fee, net_value, gift_message))
    db.commit()
    
    return redirect(url_for('site_view', site_url=site_url))

# --- API para Álbum Compartilhado ---

@app.route('/<site_url>/upload_photo', methods=['POST'])
def upload_photo(site_url):
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE site_url = ?', (site_url,)).fetchone()
    
    if user is None:
        return jsonify({'success': False, 'message': 'Site não encontrado'}), 404
        
    # Mock: Apenas simula o upload, guardando um nome de ficheiro fictício
    # Na vida real, o ficheiro seria guardado no /static/uploads
    
    photo_file = request.files.get('photo')
    if photo_file:
        filename = f"photo_{user['id']}_{len(db.execute('SELECT * FROM photos WHERE user_id = ?', (user['id'],)).fetchall()) + 1}.jpg"
        # Simulação de guardar o ficheiro
        # photo_file.save(os.path.join(app.root_path, 'static', 'uploads', filename))
        
        db.execute('INSERT INTO photos (user_id, filename, caption) VALUES (?, ?, ?)',
                   (user['id'], filename, request.form.get('caption', 'Foto do Convidado')))
        db.commit()
        
    return redirect(url_for('site_view', site_url=site_url))

# --- API para Mensagens de Convidados ---

@app.route('/<site_url>/send_message', methods=['POST'])
def send_message(site_url):
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE site_url = ?', (site_url,)).fetchone()
    
    if user is None:
        return jsonify({'success': False, 'message': 'Site não encontrado'}), 404
        
    sender_name = request.form['sender_name']
    message_text = request.form['message_text']
    
    db.execute('INSERT INTO messages (user_id, sender_name, message_text) VALUES (?, ?, ?)',
               (user['id'], sender_name, message_text))
    db.commit()
    
    return redirect(url_for('site_view', site_url=site_url))

# --- Rotas de Planos e Upgrade ---

@app.route('/plans')
def plans():
    return render_template('plans.html', plans=PLANS)

@app.route('/upgrade/<plan_name>')
def upgrade(plan_name):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if plan_name not in PLANS:
        return redirect(url_for('plans'))
        
    user_id = session['user_id']
    db = get_db()
    
    # Mock: Simula a subscrição
    db.execute('UPDATE users SET plan = ? WHERE id = ?', (plan_name, user_id))
    db.commit()
    
    return redirect(url_for('dashboard'))

# --- Rota de Blog Mock ---

@app.route('/blog')
def blog():
    # Mock de artigos de blog
    articles = [
        {'title': '10 Dicas para o Casamento Perfeito', 'summary': 'Planeamento, fornecedores e muito mais.'},
        {'title': 'Como Escolher o Tema do Seu Site', 'summary': 'Guia para combinar cores e fontes.'}
    ]
    return render_template('blog.html', articles=articles)

# --- Inicialização ---

if __name__ == '__main__':
    from flask import g # Importar g aqui para evitar erro de contexto
    if not os.path.exists(DATABASE):
        print("A inicializar a base de dados...")
        init_db()
    app.run(debug=True)
