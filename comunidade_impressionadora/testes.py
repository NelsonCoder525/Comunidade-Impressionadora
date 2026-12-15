
from comunidade_impressionadora import app, database
from comunidade_impressionadora.models import Usuario, Post

#cria o banco
with app.app_context():
    database.create_all()



#cria instâncias do usuário a ser cadastrado na tabela Usuários
# with app.app_context():
#     usuario = Usuario(username='Nelson', email='nelsonr525@hotmail.com', senha='123456')
#     usuario2 = Usuario(username='Júnior', email='nelsonrqj@gmail.com', senha='654321')


# grava na sessão


#     database.session.add(usuario)
#     database.session.add(usuario2)
    
# altera o banco    
#     database.session.commit()
    
#     meus_usuarios = Usuario.query.all()#com .all pega todos usuários
#     for usuario in meus_usuarios:
#         print(usuario.username)
    
#     usuario_teste = Usuario.query.filter_by(email="nelsonr525@hotmail.com").first()
#     print(usuario_teste.id)
    
#     lista_posts = []
#     meu_post = Post(titulo="Teste 1", corpo="Palavras inteligíveis", id_usuario=2)
#     lista_posts.append(meu_post)
#     meu_post_2 = Post(titulo="Teste 2", corpo="Olá Mundo", id_usuario=1)
#     lista_posts.append(meu_post_2)
#     database.session.add_all(lista_posts)
    
#     database.session.commit()
    
    # posts_tests = Post.query.all()
    
    # for post in posts_tests:
    #     print(post.autor.username, post.corpo)
    
    # database.drop_all()
    # database.create_all()