from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///autosalon.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Модели базы данных
class Car(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    brand = db.Column(db.String(100), nullable=False)
    model = db.Column(db.String(100), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    color = db.Column(db.String(50), nullable=False)
    mileage = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='available')  # available, sold
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100))
    address = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    car_id = db.Column(db.Integer, db.ForeignKey('car.id'), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    sale_price = db.Column(db.Float, nullable=False)
    sale_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    car = db.relationship('Car')
    customer = db.relationship('Customer')

# Маршруты
@app.route('/')
def index():
    cars = Car.query.all()
    total_cars = len(cars)
    available_cars = len([c for c in cars if c.status == 'available'])
    total_sales = Sale.query.count()
    return render_template('index.html', 
                         total_cars=total_cars, 
                         available_cars=available_cars,
                         total_sales=total_sales)

@app.route('/cars')
def cars():
    status_filter = request.args.get('status', 'all')
    if status_filter == 'all':
        cars_list = Car.query.all()
    else:
        cars_list = Car.query.filter_by(status=status_filter).all()
    return render_template('cars.html', cars=cars_list)

@app.route('/car/<int:car_id>')
def car_detail(car_id):
    car = Car.query.get_or_404(car_id)
    return render_template('car_detail.html', car=car)

@app.route('/add_car', methods=['GET', 'POST'])
def add_car():
    if request.method == 'POST':
        car = Car(
            brand=request.form['brand'],
            model=request.form['model'],
            year=int(request.form['year']),
            price=float(request.form['price']),
            color=request.form['color'],
            mileage=int(request.form['mileage']),
            description=request.form['description']
        )
        db.session.add(car)
        db.session.commit()
        return redirect(url_for('cars'))
    return render_template('add_car.html')

@app.route('/customers')
def customers():
    customers_list = Customer.query.all()
    return render_template('customers.html', customers=customers_list)

@app.route('/add_customer', methods=['GET', 'POST'])
def add_customer():
    if request.method == 'POST':
        customer = Customer(
            name=request.form['name'],
            phone=request.form['phone'],
            email=request.form['email'],
            address=request.form['address']
        )
        db.session.add(customer)
        db.session.commit()
        return redirect(url_for('customers'))
    return render_template('add_customer.html')

@app.route('/sales')
def sales():
    sales_list = Sale.query.all()
    return render_template('sales.html', sales=sales_list)

@app.route('/add_sale', methods=['GET', 'POST'])
def add_sale():
    if request.method == 'POST':
        car_id = int(request.form['car_id'])
        customer_id = int(request.form['customer_id'])
        sale_price = float(request.form['sale_price'])
        
        car = Car.query.get(car_id)
        car.status = 'sold'
        
        sale = Sale(
            car_id=car_id,
            customer_id=customer_id,
            sale_price=sale_price
        )
        db.session.add(sale)
        db.session.commit()
        return redirect(url_for('sales'))
    
    cars = Car.query.filter_by(status='available').all()
    customers_list = Customer.query.all()
    return render_template('add_sale.html', cars=cars, customers=customers_list)

@app.route('/statistics')
def statistics():
    total_cars = Car.query.count()
    sold_cars = Car.query.filter_by(status='sold').count()
    available_cars = Car.query.filter_by(status='available').count()
    total_customers = Customer.query.count()
    total_sales = Sale.query.count()
    
    total_revenue = db.session.query(db.func.sum(Sale.sale_price)).scalar() or 0
    
    return render_template('statistics.html',
                         total_cars=total_cars,
                         sold_cars=sold_cars,
                         available_cars=available_cars,
                         total_customers=total_customers,
                         total_sales=total_sales,
                         total_revenue=total_revenue)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='127.0.0.1', port=5000)
