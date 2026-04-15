from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'clave_secreta'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///erp_contactos.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Modelos
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Contacto(db.Model):
    __tablename__ = 'contactos'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    mobile = db.Column(db.String(20))
    company = db.Column(db.String(100))
    title = db.Column(db.String(100))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Rutas
@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('apps'))
        else:
            flash('Usuario o contraseña incorrectos', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Usuario ya existe', 'danger')
            return redirect(url_for('register'))
        
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registro exitoso', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/apps')
@login_required
def apps():
    return render_template('apps.html')

@app.route('/contactos')
@login_required
def listar_contactos():
    contactos = Contacto.query.filter_by(user_id=current_user.id).all()
    return render_template('contactos.html', contactos=contactos)

@app.route('/contactos/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_contacto():
    if request.method == 'POST':
        nuevo = Contacto(
            name=request.form['name'],
            email=request.form['email'],
            phone=request.form['phone'],
            mobile=request.form['mobile'],
            company=request.form['company'],
            title=request.form['title'],
            user_id=current_user.id
        )
        db.session.add(nuevo)
        db.session.commit()
        flash('Contacto creado', 'success')
        return redirect(url_for('listar_contactos'))
    return render_template('contacto_form.html', titulo='Nuevo Contacto')

@app.route('/contactos/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_contacto(id):
    contacto = Contacto.query.get_or_404(id)
    if contacto.user_id != current_user.id:
        flash('No autorizado', 'danger')
        return redirect(url_for('listar_contactos'))
    if request.method == 'POST':
        contacto.name = request.form['name']
        contacto.email = request.form['email']
        contacto.phone = request.form['phone']
        contacto.mobile = request.form['mobile']
        contacto.company = request.form['company']
        contacto.title = request.form['title']
        db.session.commit()
        flash('Contacto actualizado', 'success')
        return redirect(url_for('listar_contactos'))
    return render_template('contacto_form.html', titulo='Editar Contacto', contacto=contacto)

@app.route('/contactos/eliminar/<int:id>')
@login_required
def eliminar_contacto(id):
    contacto = Contacto.query.get_or_404(id)
    if contacto.user_id == current_user.id:
        db.session.delete(contacto)
        db.session.commit()
        flash('Contacto eliminado', 'success')
    return redirect(url_for('listar_contactos'))

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Base de datos creada correctamente")
        print("Servidor iniciado en http://127.0.0.1:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)