from flask import render_template, url_for, request, flash, redirect
from comunidade_impressionadora.forms import FormLogin, FormCriarConta, FormPost, Form_Editar_Perfil
from comunidade_impressionadora import app, database, bcrypt
from comunidade_impressionadora.models import Usuario, Post
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.utils import secure_filename
import os
import secrets
from PIL import Image
from datetime import timezone
from zoneinfo import ZoneInfo
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField
import io


USA_SUPABASE = bool(os.getenv("SUPABASE_URL"))
BUCKET = "fotos_perfil"

if USA_SUPABASE:
    from supabase import create_client
    supabase = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])

lista_posts = []


with app.app_context():
    

    def curso_cores(curso):
        dict_curso_cores = {
                "Excel Impressionador": "primary",
                "VBA Impressionador": "secondary",
                "PowerBI Impressionador": "success",
                "Python Impressionador": "danger",
                "Apresentações Impressionadoras": "warning",
                "SQL Impressionador": "info"            
                           }
        return dict_curso_cores[curso]
    
    # def qtde_posts(usuario):
    #     return len(usuario.posts)

    def url_foto(nome):
        if not nome:
            return url_for('static', filename='fotos_perfil/default.jpg')
        if nome.startswith('http'):
            return nome
        return url_for('static', filename=f'fotos_perfil/{nome}')

    @app.context_processor
    def injeta_url_foto():
        return dict(url_foto=url_foto)
    
    def salvar_imagem(imagem):
            #adicionar o código no nome da imagem
            codigo = secrets.token_hex(8)
            nome, extensao = os.path.splitext(imagem.filename)
            nome_arquivo = nome + codigo + extensao
            caminho_completo = os.path.join(app.root_path, 'static/fotos_perfil', nome_arquivo)
            
            #reduzir a imagem
            tamanho = (400, 400)
            imagem_reduzida = Image.open(imagem)
            imagem_reduzida.thumbnail(tamanho)
            
            formato = imagem_reduzida.format or "PNG"
    
            
            #salvar a imagem
            
            
            if USA_SUPABASE:
                buffer = io.BytesIO()
                imagem_reduzida.save(buffer, format=formato)
                supabase.storage.from_(BUCKET).upload(
                    path=nome_arquivo,
                    file=buffer.getvalue(),
                    file_options={"content-type": imagem.mimetype or "image/png"},
                )
                return supabase.storage.from_(BUCKET).get_public_url(nome_arquivo)
                    
            imagem_reduzida.save(caminho_completo)
            return nome_arquivo
            
    def atualizar_cursos(form):
             lista_de_cursos = []
             cursos = "Não informado"
             for campo in form:
                if 'curso_' in campo.name and campo.data == True:
                    nome_curso = str(campo.label.text)
                    lista_de_cursos.append(nome_curso)
                    cursos = ';'.join(lista_de_cursos)
                
             return cursos









    def hora_sp(data):
        
        return data.replace(tzinfo=timezone.utc).astimezone(ZoneInfo("America/Sao_Paulo"))
         




  

    @app.route('/contato')
    def contato():
        return render_template("contato.html")

    @app.route('/lista-usuarios')
    @login_required
    def usuarios():
        
        lista_usuarios = Usuario.query.all()
        
        

        
        return render_template('usuarios.html', lista_usuarios = lista_usuarios, url_foto = url_foto, curso_cores=curso_cores, print=print)
        
    @app.route('/login', methods=["GET","POST"])
    def login():
        form_login = FormLogin()
        form_criar_conta = FormCriarConta()
        
        if form_login.validate_on_submit() and 'botao_submit_login' in request.form:
            usuario = Usuario.query.filter_by(email=form_login.email.data).first()
            if usuario and bcrypt.check_password_hash(usuario.senha, form_login.senha.data):
                login_user(usuario, remember = form_login.lembrar_dados.data)
                flash(f"Login feito com sucesso no e-mail {form_login.email.data}", "alert-success")                
                par_next = request.args.get('next')
                if par_next:
                    return redirect(par_next)
                else:
                    return redirect(url_for('home'))
            else:
                flash('Falha no Login: e-mail ou senha incorretos', 'alert-danger')    
            
                
           
        
        
        if form_criar_conta.validate_on_submit() and 'botao_submit_criarconta' in request.form:
            senha_cript = bcrypt.generate_password_hash(form_criar_conta.senha.data).decode('utf-8')
            usuario = Usuario(username=form_criar_conta.username.data, email=form_criar_conta.email.data, senha=senha_cript)
            database.session.add(usuario)
            database.session.commit()
            
            
            flash(f"Conta criada com sucesso no e-mail {form_criar_conta.email.data}", "alert-success")
            return redirect(url_for('home'))

        return render_template("login.html", form_login = form_login, form_criar_conta =  form_criar_conta)

    
    @app.route('/sair')
    @login_required
    def sair():
        logout_user()
        flash("Logout realizado com sucesso", "alert-success")
        return redirect(url_for('home'))
    
    
    
    @app.route('/perfil')
    @login_required
    def perfil():
        usuario = current_user.username
        
        if "Não informado" not in current_user.cursos:
            
            cursos = current_user.cursos
            lista_de_cursos = cursos.split(';')
            quantidade_cursos = len(lista_de_cursos)
            
        else:
            quantidade_cursos = 0
            lista_de_cursos = []
            
        foto_perfil = url_foto(current_user.foto_perfil)
        
        
            
        
        
        return render_template("perfil.html", usuario = usuario, foto_perfil=foto_perfil, quantidade_cursos=quantidade_cursos, lista_de_cursos = lista_de_cursos, curso_cores=curso_cores)

    
    
    
    
    
    
    
    @app.route('/perfil/editar', methods=["GET","POST"])
    @login_required
    def editar_perfil():
        quantidade_cursos = 0
        if "Não informado" not in current_user.cursos:
                    
                    meus_cursos = current_user.cursos
                    lista_cursos = meus_cursos.split(';')
                    quantidade_cursos = len(lista_cursos)
        
        form_editar_perfil = Form_Editar_Perfil()
        foto_perfil = url_foto(current_user.foto_perfil)
        lista_de_cursos = []
        if form_editar_perfil.validate_on_submit() and 'botao_submit_editar_perfil' in request.form:
            
            cursos = atualizar_cursos(form_editar_perfil)
            current_user.cursos = cursos
            
            current_user.username = form_editar_perfil.username.data
            current_user.email = form_editar_perfil.email.data
            
            if form_editar_perfil.foto_perfil.data:
                print(form_editar_perfil.foto_perfil.data)
                
                nome_imagem = salvar_imagem(form_editar_perfil.foto_perfil.data)
                current_user.foto_perfil = nome_imagem
            
            database.session.commit()
            flash("Perfil atualizado com sucesso", "alert-success")
            return redirect(url_for('perfil'))
        elif request.method == "GET":
           
            form_editar_perfil.username.data = current_user.username
            form_editar_perfil.email.data = current_user.email
            for campo in form_editar_perfil:
                if 'curso_' in campo.name:
                    if campo.label.text in current_user.cursos:
                        campo.data = True
        
        return render_template('editar_perfil.html', foto_perfil=foto_perfil, form_editar_perfil = form_editar_perfil, quantidade_cursos=quantidade_cursos)
    
    @app.route('/criar_post', methods=["GET","POST"])
    @login_required
    def cria_post():
        form_post = FormPost()
        post = Post()
        lista_posts = Post.query.all()
        if form_post.validate_on_submit and 'botao_submit_criarpost' in request.form:
            post.titulo = form_post.titulo.data
            post.corpo = form_post.corpo.data
            post.autor = current_user
            
            database.session.add(post)
            database.session.commit()
            
            flash("Post criado com sucesso", "alert-success")
            
            
            return redirect(url_for('home'))
        
        
        return render_template('cria_post.html', form_post = form_post, lista_posts=lista_posts, hora_sp=hora_sp, curso_cores=curso_cores)
    
    @app.route('/')
    def home():
        lista_posts = Post.query.order_by(Post.id.desc())
        
        
        return render_template('home.html', lista_posts=lista_posts, hora_sp=hora_sp, curso_cores=curso_cores, url_foto = url_foto)
    
    
    
    @app.route('/post/<post_id>')
    def exibir_post(post_id):
        post = Post.query.get(post_id)  
        if post.autor.id == current_user.id:
                  
               
            return render_template('post.html', post=post, hora_sp=hora_sp, curso_cores=curso_cores, url_foto = url_foto)
        else:
            return redirect(url_for('home'))
    
    @app.route('/excluir_post/<post_id>')
    @login_required
    def excluir_post(post_id):        
            post = Post.query.get(post_id)
            if post.autor.id == current_user.id:              
                database.session.delete(post)
                database.session.commit()
                flash("Post excluído com sucesso", "alert-success")
                return redirect(url_for('home'))
            else:
                flash("Este post não é seu para deletar", "alert-danger")
                return redirect(url_for('home'))            
            
    @app.route('/editar_post/<post_id>', methods=["GET","POST"])
    @login_required
    def editar_post(post_id):  
                 
        post = Post.query.get(post_id)
        
        
        if post.autor.id == current_user.id:
            form_post = FormPost() 
            
            if form_post.validate_on_submit() and 'botao_submit_criarpost' in request.form:
                post.titulo = form_post.titulo.data
                post.corpo = form_post.corpo.data
                
                database.session.commit()
                flash("Post editado com sucesso", "alert-success")
                return redirect(url_for('exibir_post', post_id=post.id))
            
            elif request.method == "GET":
                form_post.titulo.data = post.titulo
                form_post.corpo.data = post.corpo    
            return render_template('editar_post.html', post=post, hora_sp=hora_sp, curso_cores=curso_cores, form_post=form_post, texto_botao="Editar Post") 
        else:
             
             form_post = None
             flash("Este post não é seu para editar", "alert-danger")   
        
             return redirect(url_for('home'))
            