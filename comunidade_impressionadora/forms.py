from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, InputRequired, ValidationError
from comunidade_impressionadora.models import Usuario
from flask_login import current_user
from flask_wtf.file import FileField, FileAllowed

class FormCriarConta(FlaskForm):
    username = StringField("Nome de Usuário", validators=[DataRequired()])
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    senha = PasswordField("Senha", validators=[DataRequired(), Length(6, 20)])
    confirmacao = PasswordField("Confirmação da Senha", validators=[DataRequired(), EqualTo('senha', message='Senhas devem corresponder')])
    botao_submit_criarconta = SubmitField("Criar Conta")
    
    def validate_email(self, email):
        usuario = Usuario.query.filter_by(email=email.data).first()
        if usuario:
            raise ValidationError('E-mail já cadastrado, use outro e-mail ou faça login para continuar')
    
    
class FormLogin(FlaskForm):
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    senha = PasswordField("Senha", validators=[DataRequired(), Length(6, 20)])
    lembrar_dados = BooleanField("Lembrar dados de acesso")
    botao_submit_login = SubmitField("Login")

class FormPost(FlaskForm):
    titulo = StringField("Título do post", validators=[DataRequired()])
    corpo = TextAreaField("Corpo do Post", render_kw={"rows": 8, "cols": 20}, validators=[DataRequired()])
    botao_submit_criarpost = SubmitField("Criar Post")
    
class Form_Editar_Perfil(FlaskForm):
    foto_perfil = FileField("Atualizar foto de perfil", validators=[FileAllowed(['jpg', 'png','jpeg'])] )
    username = StringField("Nome de Usuário", validators=[DataRequired()])
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    
    curso_excel = BooleanField("Excel Impressionador")
    curso_vba = BooleanField("VBA Impressionador")
    curso_powerbi = BooleanField("PowerBI Impressionador")
    curso_python = BooleanField("Python Impressionador")
    curso_ppt = BooleanField("Apresentações Impressionadoras")
    curso_sql = BooleanField("SQL Impressionador")


    

    
    botao_submit_editar_perfil = SubmitField("Confirmar Edição")
    
    def validate_email(self, email):
            if current_user.email != email.data:        
                usuario = Usuario.query.filter_by(email=email.data).first()
                if usuario:
                    raise ValidationError('E-mail já cadastrado, use outro e-mail ou faça login para continuar')