from flask import render_template, request, redirect, url_for, flash, jsonify, make_response
from app import app, db
from models import Category, Student, Instructor, InstructorCategory, Payment, Expense
from forms import CategoryForm, StudentForm, InstructorForm, ExpenseForm, PaymentForm
from datetime import datetime
from sqlalchemy import func
import logging

@app.route('/')
def dashboard():
    # Calculate dashboard statistics
    total_students = Student.query.filter_by(is_active=True).count()
    total_instructors = Instructor.query.filter_by(is_active=True).count()
    
    # Calculate total revenue from payments
    total_revenue = db.session.query(func.sum(Payment.amount)).scalar() or 0
    
    # Calculate total expenses
    total_expenses = db.session.query(func.sum(Expense.amount)).scalar() or 0
    
    # Calculate net profit
    net_profit = total_revenue - total_expenses
    
    # Recent students (last 5)
    recent_students = Student.query.order_by(Student.admission_date.desc()).limit(5).all()
    
    return render_template('dashboard.html',
                         total_students=total_students,
                         total_instructors=total_instructors,
                         total_revenue=total_revenue,
                         total_expenses=total_expenses,
                         net_profit=net_profit,
                         recent_students=recent_students)

# Category Routes
@app.route('/categories')
def categories():
    categories = Category.query.all()
    return render_template('categories/index.html', categories=categories)

@app.route('/categories/add', methods=['GET', 'POST'])
def add_category():
    form = CategoryForm()
    if form.validate_on_submit():
        category = Category(
            name=form.name.data,
            description=form.description.data
        )
        db.session.add(category)
        db.session.commit()
        flash('Category added successfully!', 'success')
        return redirect(url_for('categories'))
    return render_template('categories/form.html', form=form, title='Add Category')

@app.route('/categories/edit/<int:id>', methods=['GET', 'POST'])
def edit_category(id):
    category = Category.query.get_or_404(id)
    form = CategoryForm(obj=category)
    if form.validate_on_submit():
        category.name = form.name.data
        category.description = form.description.data
        db.session.commit()
        flash('Category updated successfully!', 'success')
        return redirect(url_for('categories'))
    return render_template('categories/form.html', form=form, title='Edit Category')

@app.route('/categories/delete/<int:id>')
def delete_category(id):
    category = Category.query.get_or_404(id)
    if category.students:
        flash('Cannot delete category with enrolled students!', 'error')
    else:
        db.session.delete(category)
        db.session.commit()
        flash('Category deleted successfully!', 'success')
    return redirect(url_for('categories'))

# Student Routes
@app.route('/students')
def students():
    page = request.args.get('page', 1, type=int)
    students = Student.query.filter_by(is_active=True).paginate(
        page=page, per_page=10, error_out=False)
    return render_template('students/index.html', students=students)

@app.route('/students/add', methods=['GET', 'POST'])
def add_student():
    form = StudentForm()
    if form.validate_on_submit():
        # Calculate monthly installment (total fee / 6 months)
        monthly_installment = form.total_fee.data / 6
        
        student = Student(
            full_name=form.full_name.data,
            father_name=form.father_name.data,
            student_contact=form.student_contact.data,
            father_contact=form.father_contact.data,
            student_cnic=form.student_cnic.data,
            father_cnic=form.father_cnic.data,
            address=form.address.data,
            category_id=form.category_id.data,
            total_fee=form.total_fee.data,
            monthly_installment=monthly_installment
        )
        db.session.add(student)
        db.session.commit()
        flash('Student added successfully!', 'success')
        return redirect(url_for('students'))
    return render_template('students/form.html', form=form, title='Add Student')

@app.route('/students/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    student = Student.query.get_or_404(id)
    form = StudentForm(obj=student)
    if form.validate_on_submit():
        student.full_name = form.full_name.data
        student.father_name = form.father_name.data
        student.student_contact = form.student_contact.data
        student.father_contact = form.father_contact.data
        student.student_cnic = form.student_cnic.data
        student.father_cnic = form.father_cnic.data
        student.address = form.address.data
        student.category_id = form.category_id.data
        student.total_fee = form.total_fee.data
        student.monthly_installment = form.total_fee.data / 6
        db.session.commit()
        flash('Student updated successfully!', 'success')
        return redirect(url_for('students'))
    return render_template('students/form.html', form=form, title='Edit Student')

@app.route('/students/delete/<int:id>')
def delete_student(id):
    student = Student.query.get_or_404(id)
    student.is_active = False
    db.session.commit()
    flash('Student deactivated successfully!', 'success')
    return redirect(url_for('students'))

@app.route('/students/<int:id>/payment', methods=['GET', 'POST'])
def add_payment(id):
    student = Student.query.get_or_404(id)
    form = PaymentForm()
    if form.validate_on_submit():
        payment = Payment(
            student_id=student.id,
            amount=form.amount.data,
            payment_method=form.payment_method.data,
            notes=form.notes.data
        )
        db.session.add(payment)
        db.session.commit()
        flash('Payment recorded successfully!', 'success')
        return redirect(url_for('students'))
    return render_template('students/payment_form.html', form=form, student=student)

@app.route('/students/<int:id>/admission-slip')
def admission_slip(id):
    student = Student.query.get_or_404(id)
    return render_template('students/admission_slip.html', student=student)

# Instructor Routes
@app.route('/instructors')
def instructors():
    instructors = Instructor.query.filter_by(is_active=True).all()
    return render_template('instructors/index.html', instructors=instructors)

@app.route('/instructors/add', methods=['GET', 'POST'])
def add_instructor():
    form = InstructorForm()
    if form.validate_on_submit():
        instructor = Instructor(
            full_name=form.full_name.data,
            email=form.email.data,
            phone=form.phone.data,
            address=form.address.data,
            qualification=form.qualification.data,
            experience_years=form.experience_years.data,
            salary=form.salary.data
        )
        db.session.add(instructor)
        db.session.commit()
        flash('Instructor added successfully!', 'success')
        return redirect(url_for('instructors'))
    return render_template('instructors/form.html', form=form, title='Add Instructor')

@app.route('/instructors/edit/<int:id>', methods=['GET', 'POST'])
def edit_instructor(id):
    instructor = Instructor.query.get_or_404(id)
    form = InstructorForm(obj=instructor)
    if form.validate_on_submit():
        instructor.full_name = form.full_name.data
        instructor.email = form.email.data
        instructor.phone = form.phone.data
        instructor.address = form.address.data
        instructor.qualification = form.qualification.data
        instructor.experience_years = form.experience_years.data
        instructor.salary = form.salary.data
        db.session.commit()
        flash('Instructor updated successfully!', 'success')
        return redirect(url_for('instructors'))
    return render_template('instructors/form.html', form=form, title='Edit Instructor')

@app.route('/instructors/delete/<int:id>')
def delete_instructor(id):
    instructor = Instructor.query.get_or_404(id)
    instructor.is_active = False
    db.session.commit()
    flash('Instructor deactivated successfully!', 'success')
    return redirect(url_for('instructors'))

# Finance Routes
@app.route('/finance')
def finance():
    # Calculate financial statistics
    total_revenue = db.session.query(func.sum(Payment.amount)).scalar() or 0
    total_expenses = db.session.query(func.sum(Expense.amount)).scalar() or 0
    net_profit = total_revenue - total_expenses
    
    # Get recent expenses
    recent_expenses = Expense.query.order_by(Expense.expense_date.desc()).limit(10).all()
    
    return render_template('finance/index.html',
                         total_revenue=total_revenue,
                         total_expenses=total_expenses,
                         net_profit=net_profit,
                         recent_expenses=recent_expenses)

@app.route('/finance/expense/add', methods=['GET', 'POST'])
def add_expense():
    form = ExpenseForm()
    if form.validate_on_submit():
        expense = Expense(
            title=form.title.data,
            description=form.description.data,
            amount=form.amount.data,
            category=form.category.data
        )
        db.session.add(expense)
        db.session.commit()
        flash('Expense added successfully!', 'success')
        return redirect(url_for('finance'))
    return render_template('finance/expense_form.html', form=form, title='Add Expense')

@app.route('/finance/expense/edit/<int:id>', methods=['GET', 'POST'])
def edit_expense(id):
    expense = Expense.query.get_or_404(id)
    form = ExpenseForm(obj=expense)
    if form.validate_on_submit():
        expense.title = form.title.data
        expense.description = form.description.data
        expense.amount = form.amount.data
        expense.category = form.category.data
        db.session.commit()
        flash('Expense updated successfully!', 'success')
        return redirect(url_for('finance'))
    return render_template('finance/expense_form.html', form=form, title='Edit Expense')

@app.route('/finance/expense/delete/<int:id>')
def delete_expense(id):
    expense = Expense.query.get_or_404(id)
    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted successfully!', 'success')
    return redirect(url_for('finance'))
