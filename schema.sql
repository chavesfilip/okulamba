DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS site_data;
DROP TABLE IF EXISTS rsvps;
DROP TABLE IF EXISTS gifts;
DROP TABLE IF EXISTS photos;
DROP TABLE IF EXISTS messages;

-- Tabela de Utilizadores (Casais)
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    site_url TEXT UNIQUE NOT NULL,
    plan TEXT NOT NULL DEFAULT 'basic' -- basic, classic, black
);

-- Tabela de Dados do Site (Personalização)
CREATE TABLE site_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    story TEXT,
    theme TEXT NOT NULL DEFAULT 'modern',
    map_embed TEXT,
    playlist_embed TEXT,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Tabela de RSVP (Convidados)
CREATE TABLE rsvps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    guests INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'Pendente', -- Pendente, Confirmado, Não Confirmado
    event TEXT NOT NULL DEFAULT 'Casamento Principal',
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Tabela de Presentes (Mock de Doações)
CREATE TABLE gifts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    donor_name TEXT NOT NULL,
    value REAL NOT NULL,
    fee REAL NOT NULL,
    net_value REAL NOT NULL,
    message TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Tabela de Fotos (Álbum Compartilhado)
CREATE TABLE photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    filename TEXT NOT NULL, -- Mock de nome de ficheiro
    caption TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Tabela de Mensagens (Chat Simples)
CREATE TABLE messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    sender_name TEXT NOT NULL,
    message_text TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Inserir dados de exemplo (Casal Fictício)
INSERT INTO users (username, password, site_url, plan) VALUES ('joaoemaria', '123456', 'joao-e-maria', 'classic');
INSERT INTO site_data (user_id, title, story, theme, map_embed, playlist_embed) VALUES (1, 'O Casamento de João & Maria', 'Conhecemo-nos numa festa e o resto é história...', 'rustic', 'https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3112.798485777976!2d-9.135517384650762!3d38.7222529795992!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0xd19337f1b2d3f9f%3A0x1c9b2d9b2d9b2d9b!2sPra%C3%A7a%20do%20Com%C3%A9rcio!5e0!3m2!1spt-PT!4v1633024800000!5m2!1spt-PT', 'https://www.youtube.com/embed/dQw4w9WgXcQ?si=Yt0w4w9WgXcQ');
INSERT INTO rsvps (user_id, name, guests, status, event) VALUES (1, 'Ana Silva', 2, 'Confirmado', 'Casamento Principal');
INSERT INTO rsvps (user_id, name, guests, status, event) VALUES (1, 'Pedro Santos', 1, 'Pendente', 'Casamento Principal');
INSERT INTO gifts (user_id, donor_name, value, fee, net_value, message) VALUES (1, 'Tia Sofia', 100.00, 3.89, 96.11, 'Muitas felicidades!');
INSERT INTO photos (user_id, filename, caption) VALUES (1, 'photo_1_1.jpg', 'O nosso primeiro encontro');
INSERT INTO messages (user_id, sender_name, message_text) VALUES (1, 'Mãe da Noiva', 'Que dia lindo! Amo-vos!');
