# 🧠 Sistema de Reconhecimento Facial com Acesso via Flask

Aplicação web que usa **reconhecimento facial** para liberar acesso administrativo e integrar dados de usuários consumidos de uma API.  
Baseada em Flask e OpenCV, a aplicação identifica o administrador (“admin”) via webcam e exibe o painel (`dashboard`) com dados obtidos da API externa.

> ⚠️ **Atenção:** este é um protótipo acadêmico. Não utilizar em ambiente de produção sem revisar segurança, LGPD e autenticação.

---

## 🚀 Estrutura do Projeto

```
.
├── app.py                   # Servidor Flask principal
├── verificacao.py           # Módulo de reconhecimento facial usado pelo Flask
├── captura_dataset.py       # Captura e salva imagens do rosto
├── treino_lbph.py           # Treina o modelo LBPH com o dataset
├── dataset/                 # Imagens de treinamento (rostos)
├── trainer.yml              # Modelo LBPH treinado
├── labels.txt               # Mapeia IDs → nomes
├── templates/
│   ├── index.html           # Página inicial (stream de vídeo)
│   └── dashboard.html       # Página administrativa
```

---

## 🧩 Etapas do Sistema

### 1️⃣ Captura de Imagens (`captura_dataset.py`)

- Solicita o nome do usuário e cria pasta `dataset/<nome>`.
- Usa a webcam para capturar até 100 fotos do rosto.
- Salva apenas as regiões de face detectadas.
- Pressione **ESC** para encerrar.

```bash
python captura_dataset.py
```

---

### 2️⃣ Treinamento do Modelo (`treino_lbph.py`)

- Lê as imagens de todas as pastas dentro de `dataset/`.
- Gera o modelo `trainer.yml` (LBPH).
- Cria `labels.txt` com IDs e nomes dos usuários.

```bash
python treino_lbph.py
```

---

### 3️⃣ Verificação Facial e Integração com Flask (`app.py` + `verificacao.py`)

#### `verificacao.py`
- Implementa a classe `VideoCamera`, que:
  - Inicializa a webcam.
  - Carrega o modelo LBPH (`trainer.yml`).
  - Lê os rótulos (`labels.txt`).
  - Detecta rostos e identifica se o rosto reconhecido é “admin”.
  - Detecta movimento para evitar fraudes (usuário parado demais).
  - Retorna frames processados em tempo real (com nome, cor e status).

#### `app.py`
- Cria um servidor Flask com as rotas principais:

| Rota | Função |
|------|--------|
| `/` | Exibe a tela inicial com stream da câmera |
| `/video_feed` | Stream contínuo de frames com detecção facial |
| `/check_admin` | Verifica se o rosto “admin” foi reconhecido |
| `/dashboard` | Exibe dados da API apenas se “admin” autenticado |
| `/logout` | Finaliza sessão e retorna à tela inicial |

A rota `/check_admin` verifica se o reconhecimento facial detectou o administrador e, se sim, cria uma sessão que libera o acesso ao `/dashboard`.

---

## 🔗 Conexão entre Reconhecimento Facial e Aplicação

1. **Fluxo de reconhecimento**
   - A câmera é aberta quando o usuário acessa `/video_feed`.
   - O módulo `VideoCamera` (em `verificacao.py`) processa cada frame, reconhece rostos e define `admin_detected`.

2. **Integração com Flask**
   - `app.py` consulta o atributo `camera.admin_detected`.
   - Se for `"admin"`, cria uma sessão (`session['admin_detected'] = True`).
   - Essa sessão é usada para liberar acesso ao `/dashboard`.

3. **Fluxo de autorização**
   - Usuário → acessa `/` → rosto verificado.
   - Se reconhecido como admin → redireciona para `/dashboard`.
   - Caso contrário → retorna erro **403 (Não autorizado)**.

---

## ⚙️ Requisitos

- Python 3.8+
- Flask
- OpenCV (`opencv-python` e `opencv-contrib-python`)
- requests
- NumPy

Instalação rápida:

```bash
pip install flask opencv-python opencv-contrib-python numpy requests
```

---

## ▶️ Execução

1. Inicie a aplicação Flask:

```bash
python app.py
```

2. Acesse no navegador:
```
http://127.0.0.1:5000/
```

3. Verifique o rosto pelo vídeo.
4. Se reconhecido como **admin**, o sistema redireciona para o **Dashboard**.

---

## 🧠 Funcionamento do Reconhecimento Facial

O sistema utiliza o algoritmo **LBPH (Local Binary Patterns Histograms)** do OpenCV.  
Etapas:
1. As imagens são convertidas para escala de cinza.
2. O classificador Haar detecta as faces.
3. O modelo LBPH compara padrões locais da imagem detectada com o banco de rostos.
4. Se a confiança (conf < 50) for suficiente e o rosto estiver em movimento, a identificação é aceita.

---

## 🔒 Segurança

- A detecção de movimento impede tentativas de fraude (como mostrar uma foto).
- Apenas o rosto cadastrado como “admin” pode acessar a área restrita.
- Dados sensíveis (rostos e modelos) devem ser armazenados com controle de acesso.

---

## 👥 Integrantes

- **Cauã Gonçalves de Jesus** | RM97648  
- **Davi Passanha de Sousa Guerra** | RM551605  
- **Luan Silveira Macea** | RM98290  
- **Rui Amorim Siqueira** | RM98436  
- **Luigi Ferrara Sinno** | RM98047
