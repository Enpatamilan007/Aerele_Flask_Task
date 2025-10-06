from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import uuid

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///inventory.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Product(db.Model):
    product_id = db.Column(db.String(64), primary_key=True)
    name = db.Column(db.String(255), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)


class Location(db.Model):
    location_id = db.Column(db.String(64), primary_key=True)
    name = db.Column(db.String(255), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)


class ProductMovement(db.Model):
    movement_id = db.Column(db.String(64), primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    from_location = db.Column(db.String(64), db.ForeignKey('location.location_id'), nullable=True)
    to_location = db.Column(db.String(64), db.ForeignKey('location.location_id'), nullable=True)
    product_id = db.Column(db.String(64), db.ForeignKey('product.product_id'), nullable=False)
    qty = db.Column(db.Integer, nullable=False)

    product = db.relationship('Product', backref=db.backref('movements', lazy=True))
    from_location_rel = db.relationship('Location', foreign_keys=[from_location])
    to_location_rel = db.relationship('Location', foreign_keys=[to_location])


def generate_id() -> str:
    return uuid.uuid4().hex


@app.before_request
def create_tables_if_needed():
    # On first request, ensure DB tables exist
    if not hasattr(app, '_tables_created'):
        db.create_all()
        app._tables_created = True


@app.route('/')
def index():
    return render_template('index.html')


# -------- Product CRUD --------
@app.route('/products')
def list_products():
    products = Product.query.order_by(Product.name).all()
    return render_template('products/list.html', products=products)


@app.route('/products/create', methods=['GET', 'POST'])
def create_product():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip() or None
        if not name:
            flash('Name is required', 'danger')
            return render_template('products/form.html', product=None)
        product = Product(product_id=generate_id(), name=name, description=description)
        try:
            db.session.add(product)
            db.session.commit()
            flash('Product created', 'success')
            return redirect(url_for('list_products'))
        except Exception as exc:
            db.session.rollback()
            flash(f'Error creating product: {exc}', 'danger')
    return render_template('products/form.html', product=None)


@app.route('/products/<product_id>/edit', methods=['GET', 'POST'])
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip() or None
        if not name:
            flash('Name is required', 'danger')
            return render_template('products/form.html', product=product)
        product.name = name
        product.description = description
        try:
            db.session.commit()
            flash('Product updated', 'success')
            return redirect(url_for('list_products'))
        except Exception as exc:
            db.session.rollback()
            flash(f'Error updating product: {exc}', 'danger')
    return render_template('products/form.html', product=product)


@app.route('/products/<product_id>/delete', methods=['POST'])
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    try:
        db.session.delete(product)
        db.session.commit()
        flash('Product deleted', 'success')
    except Exception as exc:
        db.session.rollback()
        flash(f'Error deleting product: {exc}', 'danger')
    return redirect(url_for('list_products'))


# -------- Location CRUD --------
@app.route('/locations')
def list_locations():
    locations = Location.query.order_by(Location.name).all()
    return render_template('locations/list.html', locations=locations)


@app.route('/locations/create', methods=['GET', 'POST'])
def create_location():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip() or None
        if not name:
            flash('Name is required', 'danger')
            return render_template('locations/form.html', location=None)
        location = Location(location_id=generate_id(), name=name, description=description)
        try:
            db.session.add(location)
            db.session.commit()
            flash('Location created', 'success')
            return redirect(url_for('list_locations'))
        except Exception as exc:
            db.session.rollback()
            flash(f'Error creating location: {exc}', 'danger')
    return render_template('locations/form.html', location=None)


@app.route('/locations/<location_id>/edit', methods=['GET', 'POST'])
def edit_location(location_id):
    location = Location.query.get_or_404(location_id)
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip() or None
        if not name:
            flash('Name is required', 'danger')
            return render_template('locations/form.html', location=location)
        location.name = name
        location.description = description
        try:
            db.session.commit()
            flash('Location updated', 'success')
            return redirect(url_for('list_locations'))
        except Exception as exc:
            db.session.rollback()
            flash(f'Error updating location: {exc}', 'danger')
    return render_template('locations/form.html', location=location)


@app.route('/locations/<location_id>/delete', methods=['POST'])
def delete_location(location_id):
    location = Location.query.get_or_404(location_id)
    try:
        db.session.delete(location)
        db.session.commit()
        flash('Location deleted', 'success')
    except Exception as exc:
        db.session.rollback()
        flash(f'Error deleting location: {exc}', 'danger')
    return redirect(url_for('list_locations'))


# -------- Product Movement CRUD --------
@app.route('/movements')
def list_movements():
    movements = ProductMovement.query.order_by(ProductMovement.timestamp.desc()).all()
    products = {p.product_id: p for p in Product.query.all()}
    locations = {l.location_id: l for l in Location.query.all()}
    return render_template('movements/list.html', movements=movements, products=products, locations=locations)


@app.route('/movements/create', methods=['GET', 'POST'])
def create_movement():
    products = Product.query.order_by(Product.name).all()
    locations = Location.query.order_by(Location.name).all()
    if request.method == 'POST':
        product_id = request.form.get('product_id')
        from_location = request.form.get('from_location') or None
        to_location = request.form.get('to_location') or None
        qty_raw = request.form.get('qty', '0').strip()
        try:
            qty = int(qty_raw)
        except ValueError:
            qty = 0
        if not product_id or qty <= 0:
            flash('Product and positive quantity are required', 'danger')
            return render_template('movements/form.html', movement=None, products=products, locations=locations)
        if not from_location and not to_location:
            flash('At least one of From or To location must be set', 'danger')
            return render_template('movements/form.html', movement=None, products=products, locations=locations)
        movement = ProductMovement(
            movement_id=generate_id(),
            product_id=product_id,
            from_location=from_location,
            to_location=to_location,
            qty=qty,
        )
        try:
            db.session.add(movement)
            db.session.commit()
            flash('Movement recorded', 'success')
            return redirect(url_for('list_movements'))
        except Exception as exc:
            db.session.rollback()
            flash(f'Error creating movement: {exc}', 'danger')
    return render_template('movements/form.html', movement=None, products=products, locations=locations)


@app.route('/movements/<movement_id>/edit', methods=['GET', 'POST'])
def edit_movement(movement_id):
    movement = ProductMovement.query.get_or_404(movement_id)
    products = Product.query.order_by(Product.name).all()
    locations = Location.query.order_by(Location.name).all()
    if request.method == 'POST':
        product_id = request.form.get('product_id')
        from_location = request.form.get('from_location') or None
        to_location = request.form.get('to_location') or None
        qty_raw = request.form.get('qty', '0').strip()
        try:
            qty = int(qty_raw)
        except ValueError:
            qty = 0
        if not product_id or qty <= 0:
            flash('Product and positive quantity are required', 'danger')
            return render_template('movements/form.html', movement=movement, products=products, locations=locations)
        if not from_location and not to_location:
            flash('At least one of From or To location must be set', 'danger')
            return render_template('movements/form.html', movement=movement, products=products, locations=locations)
        movement.product_id = product_id
        movement.from_location = from_location
        movement.to_location = to_location
        movement.qty = qty
        try:
            db.session.commit()
            flash('Movement updated', 'success')
            return redirect(url_for('list_movements'))
        except Exception as exc:
            db.session.rollback()
            flash(f'Error updating movement: {exc}', 'danger')
    return render_template('movements/form.html', movement=movement, products=products, locations=locations)


@app.route('/movements/<movement_id>/delete', methods=['POST'])
def delete_movement(movement_id):
    movement = ProductMovement.query.get_or_404(movement_id)
    try:
        db.session.delete(movement)
        db.session.commit()
        flash('Movement deleted', 'success')
    except Exception as exc:
        db.session.rollback()
        flash(f'Error deleting movement: {exc}', 'danger')
    return redirect(url_for('list_movements'))


# -------- Report --------
@app.route('/report')
def report_balances():
    products = Product.query.all()
    locations = Location.query.all()

    balances = {}
    for p in products:
        for l in locations:
            balances[(p.product_id, l.location_id)] = 0

    for m in ProductMovement.query.all():
        if m.to_location:
            balances[(m.product_id, m.to_location)] = balances.get((m.product_id, m.to_location), 0) + m.qty
        if m.from_location:
            balances[(m.product_id, m.from_location)] = balances.get((m.product_id, m.from_location), 0) - m.qty

    rows = []
    for (pid, lid), qty in sorted(balances.items(), key=lambda x: (x[0][0], x[0][1])):
        if qty == 0:
            continue
        pname = next((p.name for p in products if p.product_id == pid), pid)
        lname = next((l.name for l in locations if l.location_id == lid), lid)
        rows.append({'product': pname, 'location': lname, 'qty': qty})
    return render_template('report.html', rows=rows)


if __name__ == '__main__':
    app.run(debug=True)
