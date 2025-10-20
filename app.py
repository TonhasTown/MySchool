from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
import os, math

app = Flask(__name__, static_folder='static', template_folder='templates')
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'instance', 'site.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change-this-secret')

db = SQLAlchemy(app)

class ClassGroup(db.Model):
    __tablename__ = 'class_groups'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    activities = db.relationship('Activity', backref='class_group', cascade="all, delete-orphan", lazy=True)

    def __repr__(self):
        return f'<ClassGroup {self.id} {self.name}>'

class Activity(db.Model):
    __tablename__ = 'activities'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    school = db.Column(db.String(100), nullable=False)
    class_group_id = db.Column(db.Integer, db.ForeignKey('class_groups.id'), nullable=True)

    def __repr__(self):
        return f'<Activity {self.id} {self.name}>'

def paginate_query(query, page, per_page):
    total = query.count()
    items = query.offset((page-1)*per_page).limit(per_page).all()
    pages = math.ceil(total / per_page) if per_page else 1
    return items, total, pages

@app.route('/')
def index():
    q = request.args.get('q', '').strip()
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 5))

    base_q = Activity.query.order_by(Activity.id.desc())
    if q:
        base_q = base_q.filter(Activity.name.ilike(f'%{q}%'))

    activities, total, pages = paginate_query(base_q, page, per_page)
    return render_template('index.html', activities=activities, q=q, page=page, pages=pages, total=total, per_page=per_page)

@app.route('/add', methods=['GET', 'POST'])
def add_activity():
    groups = ClassGroup.query.order_by(ClassGroup.name).all()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        school = request.form.get('school', '').strip()
        class_group_id = request.form.get('class_group_id') or None

        if not name or not description or not school:
            flash('Por favor preencha todos os campos obrigatórios.', 'danger')
            return redirect(url_for('add_activity'))

        new_activity = Activity(name=name, description=description, school=school, class_group_id=class_group_id)
        db.session.add(new_activity)
        db.session.commit()
        flash('Atividade adicionada com sucesso!', 'success')
        return redirect(url_for('index'))

    return render_template('add_activity.html', groups=groups)

@app.route('/activity/<int:activity_id>')
def activity_detail(activity_id):
    activity = Activity.query.get_or_404(activity_id)
    return render_template('activity_detail.html', activity=activity)

@app.route('/activity/<int:activity_id>/edit', methods=['GET', 'POST'])
def activity_edit(activity_id):
    activity = Activity.query.get_or_404(activity_id)
    groups = ClassGroup.query.order_by(ClassGroup.name).all()
    if request.method == 'POST':
        activity.name = request.form.get('name', activity.name).strip()
        activity.description = request.form.get('description', activity.description).strip()
        activity.school = request.form.get('school', activity.school).strip()
        class_group_id = request.form.get('class_group_id') or None
        activity.class_group_id = class_group_id

        db.session.commit()
        flash('Atividade atualizada com sucesso.', 'success')
        return redirect(url_for('activity_detail', activity_id=activity.id))

    return render_template('activity_edit.html', activity=activity, groups=groups)

@app.route('/activity/<int:activity_id>/delete', methods=['POST'])
def activity_delete(activity_id):
    activity = Activity.query.get_or_404(activity_id)
    db.session.delete(activity)
    db.session.commit()
    flash('Atividade removida.', 'success')
    return redirect(url_for('index'))

@app.route('/turmas')
def turmas_list():
    groups = ClassGroup.query.order_by(ClassGroup.name).all()
    return render_template('turmas_list.html', groups=groups)

@app.route('/turmas/add', methods=['GET', 'POST'])
def turmas_add():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        if not name:
            flash('Nome da turma é obrigatório.', 'danger')
            return redirect(url_for('turmas_add'))
        new_group = ClassGroup(name=name, description=description)
        db.session.add(new_group)
        db.session.commit()
        flash('Turma criada com sucesso.', 'success')
        return redirect(url_for('turmas_list'))
    return render_template('turmas_add.html')

@app.route('/turmas/<int:group_id>/edit', methods=['GET', 'POST'])
def turmas_edit(group_id):
    group = ClassGroup.query.get_or_404(group_id)
    if request.method == 'POST':
        group.name = request.form.get('name', group.name).strip()
        group.description = request.form.get('description', group.description).strip()
        db.session.commit()
        flash('Turma atualizada.', 'success')
        return redirect(url_for('turmas_list'))
    return render_template('turmas_edit.html', group=group)

@app.route('/turmas/<int:group_id>/delete', methods=['POST'])
def turmas_delete(group_id):
    group = ClassGroup.query.get_or_404(group_id)
    db.session.delete(group)
    db.session.commit()
    flash('Turma removida.', 'success')
    return redirect(url_for('turmas_list'))

if __name__ == '__main__':
    os.makedirs(os.path.join(basedir, 'instance'), exist_ok=True)
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
