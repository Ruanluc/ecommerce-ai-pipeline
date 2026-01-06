from flask import Flask, render_template, request, redirect, session, flash
from datetime import datetime, timedelta
from jinja2 import TemplateNotFound
import os

# Garanta que o Flask saiba onde estão os templates mesmo que o cwd mude ao rodar como serviço
TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), 'templates')
app = Flask(__name__, template_folder=TEMPLATE_DIR)
# Use variável de ambiente para a secret key em produção; mantém um fallback para desenvolvimento
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'chave_secreta_para_sessao_dev')
# Tempo de vida da sessão (ex.: 30 minutos)
app.permanent_session_lifetime = timedelta(minutes=30)


# Injeta o nome da financeira nos templates (pode ser configurado via env COMPANY_NAME)
@app.context_processor
def inject_company_name():
    return {"company_name": os.getenv('COMPANY_NAME', 'Financeira Santander')}

# Configurações de Acesso
USER_EMAIL = "ederson.r.marques@gmail.com"
USER_PASS = "611218"

# Simulação de Banco de Dados (Em um projeto real, usaríamos SQLite ou PostgreSQL)
clientes = [
    {
        "id": 1, "nome": "Exemplo Cliente", "cpf": "000.000.000-00", 
        "valor_total": 1000.0, "parcelas": 5, "vencimento": "2026-01-13", 
        "status": "aberto" # aberto ou quitado
    }
]

def calcular_status(data_vencimento):
    hoje = datetime.now().date()
    venc_dt = datetime.strptime(data_vencimento, '%Y-%m-%d').date()
    diferenca = (venc_dt - hoje).days

    if diferenca < 0 or diferenca == 0:
        return "red"     # Vencido ou Dia do Pagamento
    elif 0 < diferenca <= 7:
        return "yellow"  # Alerta (7 dias)
    else:
        return "green"   # Em dia

@app.route('/')
def login():
    try:
        return render_template('login.html')
    except TemplateNotFound:
        # Fallback simples para desenvolvimento
        return ("<h1>Login</h1>"
                "<form method='post' action='/auth'>"
                "Email: <input name='email'><br>"
                "Senha: <input name='senha' type='password'><br>"
                "<button type='submit'>Entrar</button>"
                "</form>")

@app.route('/auth', methods=['POST'])
def auth():
    email = request.form.get('email')
    senha = request.form.get('senha')
    if email == USER_EMAIL and senha == USER_PASS:
        session.permanent = True
        session['logado'] = True
        return redirect('/dashboard')
    return "Acesso Negado", 403

@app.route('/dashboard')
def dashboard():
    if not session.get('logado'): return redirect('/')
    # Adiciona o status calculado para cada cliente antes de enviar para a tela
    for c in clientes:
        c['cor'] = calcular_status(c['vencimento'])

    abertos = [c for c in clientes if c['status'] == 'aberto']
    quitados = [c for c in clientes if c['status'] == 'quitado']

    try:
        return render_template('dashboard.html', abertos=abertos, quitados=quitados)
    except TemplateNotFound:
        # Fallback simples caso os templates não existam (útil para desenvolvimento)
        html = "<h1>Dashboard</h1>"
        html += "<h2>Contas Abertas</h2><ul>"
        for c in abertos:
            html += f"<li>{c['nome']} - Vencimento: {c['vencimento']} - Status: {c['cor']}</li>"
        html += "</ul><h2>Contas Quitadas</h2><ul>"
        for c in quitados:
            html += f"<li>{c['nome']} - Vencimento: {c['vencimento']} - Status: {c['cor']}</li>"
        html += "</ul><a href='/logout'>Sair</a>"
        html += "<br><a href='/clientes/novo'>Cadastrar novo cliente</a>"
        return html


@app.route('/healthz')
def healthz():
    """Endpoint de healthcheck minimalista para monitoramento.
    Retorna 200 quando a aplicação está operando e quando o diretório de templates existe.
    """
    ok = True
    details = {}
    try:
        exists = os.path.exists(TEMPLATE_DIR)
        files = os.listdir(TEMPLATE_DIR) if exists else []
        details['templates_exist'] = exists
        details['template_files'] = files
    except Exception as e:
        details['templates_error'] = str(e)
        ok = False

    details['status'] = 'ok' if ok else 'error'
    return details, (200 if ok else 500)


@app.route('/clientes/novo')
def novo_cliente():
    try:
        return render_template('novo_cliente.html')
    except TemplateNotFound:
        # Formulário simples de cadastro para desenvolvimento
        return ("<h1>Novo Cliente</h1>"
                "<form method='post' action='/clientes'>"
                "Nome: <input name='nome' required><br>"
                "CPF: <input name='cpf' required><br>"
                "Valor Total: <input name='valor_total' required><br>"
                "Parcelas: <input name='parcelas' required><br>"
                "Vencimento (YYYY-MM-DD): <input name='vencimento' required><br>"
                "<button type='submit'>Cadastrar</button>"
                "</form>")


def _parse_cliente_form(form):
    nome = form.get('nome', '').strip()
    cpf = form.get('cpf', '').strip()
    valor_total = form.get('valor_total', '').strip()
    parcelas = form.get('parcelas', '').strip()
    vencimento = form.get('vencimento', '').strip()

    if not (nome and cpf and valor_total and parcelas and vencimento):
        return None, 'Dados incompletos'

    try:
        valor_total = float(valor_total)
        parcelas = int(parcelas)
        datetime.strptime(vencimento, '%Y-%m-%d')
    except Exception as e:
        return None, f'Dados inválidos: {e}'

    return {
        'nome': nome,
        'cpf': cpf,
        'valor_total': valor_total,
        'parcelas': parcelas,
        'vencimento': vencimento,
        'status': 'aberto'
    }, None


@app.route('/clientes', methods=['POST'])
def create_cliente():
    data, err = _parse_cliente_form(request.form)
    if err:
        flash(err)
        return redirect('/clientes/novo')

    new_id = max((c['id'] for c in clientes), default=0) + 1
    cliente = {'id': new_id, **data}
    clientes.append(cliente)
    flash('Cliente cadastrado com sucesso.')
    return redirect('/dashboard')


@app.route('/clientes/<int:cliente_id>/pagar', methods=['POST'])
def pagar_cliente(cliente_id):
    for c in clientes:
        if c['id'] == cliente_id:
            c['status'] = 'quitado'
            flash('Cliente marcado como quitado.')
            return redirect('/dashboard')
    return 'Cliente não encontrado', 404


@app.route('/clientes/<int:cliente_id>/delete', methods=['POST'])
def delete_cliente(cliente_id):
    global clientes
    clientes = [c for c in clientes if c['id'] != cliente_id]
    flash('Cliente removido.')
    return redirect('/dashboard')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    # Ative o debug apenas explicitamente via FLASK_DEBUG=1 no ambiente de desenvolvimento.
    debug_env = os.getenv('FLASK_DEBUG', '0')
    debug_mode = debug_env.lower() in ('1', 'true', 'yes')
    app.run(debug=debug_mode)