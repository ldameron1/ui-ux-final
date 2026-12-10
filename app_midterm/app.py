"""
CA — PostHog UX Analytics Lab
CSI 3210 · Oakland University
Scenario: ShopSoup — Artisanal E-Commerce Soup Store & Checkout Funnel
"""

import uuid
from posthog import Posthog
from flask import Flask, render_template, session, redirect, url_for, request
from config import POSTHOG_API_KEY, POSTHOG_HOST, STUDENT_NAME, STUDENT_EMAIL

# ── PostHog setup ─────────────────────────────────────────────
ph = Posthog(project_api_key=POSTHOG_API_KEY, host=POSTHOG_HOST, sync_mode=True)

# ── Flask setup ───────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = 'csi3210-posthog-lab'

PRODUCTS = [
    {
        'id': 'p1',
        'title': 'Creamy Tomato Basil',
        'author': 'Chef Auguste',
        'price': 8.99,
        'tag': 'Vegetarian',
        'calories': '340 kcal',
        'description': 'Vine-ripened San Marzano tomatoes simmered with sweet basil, roasted garlic, and a swirl of Vermont heavy cream.',
        'image': 'https://images.unsplash.com/photo-1547592166-23ac45744acd?auto=format&fit=crop&w=800&q=80',
    },
    {
        'id': 'p2',
        'title': 'Classic Chicken Noodle',
        'author': 'Grandma Julia',
        'price': 9.99,
        'tag': 'Hearty',
        'calories': '410 kcal',
        'description': 'Slow-simmered golden bone broth with pulled herb-roasted chicken, hand-cut egg noodles, carrots, and celery.',
        'image': 'https://images.unsplash.com/photo-1604908176997-125f25cc6f3d?auto=format&fit=crop&w=800&q=80',
    },
    {
        'id': 'p3',
        'title': 'French Onion Supreme',
        'author': 'Chef Escoffier',
        'price': 11.99,
        'tag': "Chef's Special",
        'calories': '490 kcal',
        'description': 'Caramelized Vidalia onions in rich beef & thyme consommé, topped with toasted baguette and bubbly aged Gruyère.',
        'image': 'https://images.unsplash.com/photo-1588566565463-180a5b2090d2?auto=format&fit=crop&w=800&q=80',
    },
    {
        'id': 'p4',
        'title': 'Roasted Butternut & Sage',
        'author': 'Chef Elena',
        'price': 9.49,
        'tag': 'Vegetarian',
        'calories': '310 kcal',
        'description': 'Velvety honey-roasted butternut squash blended with crispy brown-butter sage, nutmeg, and toasted pepitas.',
        'image': 'https://images.unsplash.com/photo-1476718406336-bb5a9690ee2a?auto=format&fit=crop&w=800&q=80',
    },
]

SIDES = [
    {'id': 's1', 'title': 'Crusty Sourdough Boule', 'author': 'Bistro Bakery', 'price': 2.50},
    {'id': 's2', 'title': 'Garlic Herb Focaccia',   'author': 'Bistro Bakery', 'price': 3.25},
]

ALL_ITEMS = {item['id']: item for item in (PRODUCTS + SIDES)}


def get_uid():
    if 'uid' not in session:
        session['uid'] = str(uuid.uuid4())
    return session['uid']


def get_cart_details():
    raw_cart = session.get('cart', {})
    items = []
    subtotal = 0.0
    total_qty = 0

    for item_id, qty in raw_cart.items():
        product = ALL_ITEMS.get(item_id)
        if product and qty > 0:
            line_total = round(product['price'] * qty, 2)
            subtotal += line_total
            total_qty += qty
            items.append({
                **product,
                'qty': qty,
                'line_total': line_total,
            })

    subtotal = round(subtotal, 2)
    tax = round(subtotal * 0.06, 2)
    total = round(subtotal + tax, 2)
    return items, subtotal, tax, total, total_qty


@app.context_processor
def inject_cart_count():
    _, _, _, _, total_qty = get_cart_details()
    return {'cart_count': total_qty}


# ── Routes ────────────────────────────────────────────────────

@app.route('/')
def home():
    uid = get_uid()
    ph.capture(distinct_id=uid, event='page_view', properties={
        'page':  'home',
        'title': 'ShopSoup — Artisanal Soups',
    })
    return render_template('home.html', uid=uid, featured=PRODUCTS[:3])


@app.route('/products')
def products():
    uid = get_uid()
    ph.capture(distinct_id=uid, event='page_view', properties={'page': 'products'})
    ph.capture(distinct_id=uid, event='viewed_product_list', properties={
        'category': 'Gourmet Soups',
        'count':    len(PRODUCTS),
    })
    return render_template('products.html', uid=uid, products=PRODUCTS, sides=SIDES)


@app.route('/cart')
def cart():
    uid = get_uid()
    pid = request.args.get('id')
    action = request.args.get('action', 'add')
    raw_cart = session.get('cart', {})

    if pid and pid in ALL_ITEMS:
        product = ALL_ITEMS[pid]
        if action == 'add':
            raw_cart[pid] = raw_cart.get(pid, 0) + 1
            session['cart'] = raw_cart
            session['cart_item'] = product
            ph.capture(distinct_id=uid, event='added_to_cart', properties={
                'product_id':   product['id'],
                'product_name': product['title'],
                'price':        product['price'],
            })
        elif action == 'dec':
            if raw_cart.get(pid, 0) > 1:
                raw_cart[pid] -= 1
            else:
                raw_cart.pop(pid, None)
            session['cart'] = raw_cart
        elif action == 'remove':
            raw_cart.pop(pid, None)
            session['cart'] = raw_cart

    items, subtotal, tax, total, total_qty = get_cart_details()
    return render_template(
        'cart.html',
        uid=uid,
        items=items,
        subtotal=subtotal,
        tax=tax,
        total=total,
        sides=SIDES,
    )


@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    uid = get_uid()
    items, subtotal, tax, total, total_qty = get_cart_details()

    if not items:
        fallback = PRODUCTS[0]
        session['cart'] = {fallback['id']: 1}
        items, subtotal, tax, total, total_qty = get_cart_details()

    if request.method == 'POST':
        name = request.form.get('name', STUDENT_NAME)
        email = request.form.get('email', STUDENT_EMAIL)
        order_type = request.form.get('order_type', 'Pickup')
        notes = request.form.get('notes', '')

        session['last_order'] = {
            'items': items,
            'subtotal': subtotal,
            'tax': tax,
            'total': total,
            'customer_name': name,
            'order_type': order_type,
            'notes': notes,
        }

        ph.capture(distinct_id=uid, event='$identify', properties={
            '$set': {
                'name':   name,
                'email':  email,
                'course': 'CSI3210',
            }
        })
        ph.capture(distinct_id=uid, event='started_checkout', properties={
            'cart_value': total,
            'student':    name,
            'item_count': total_qty,
            'order_type': order_type,
        })
        return redirect(url_for('confirmation'))

    ph.capture(distinct_id=uid, event='page_view', properties={'page': 'checkout'})
    user = session.get('user', {})
    return render_template(
        'checkout.html',
        uid=uid,
        items=items,
        subtotal=subtotal,
        tax=tax,
        total=total,
        default_name=user.get('name', STUDENT_NAME),
        default_email=user.get('email', STUDENT_EMAIL),
    )


@app.route('/confirmation')
def confirmation():
    uid = get_uid()
    order_id = f'ORD-{uid[:8].upper()}'
    last_order = session.get('last_order')

    if not last_order:
        items, subtotal, tax, total, _ = get_cart_details()
        if not items:
            items = [{**PRODUCTS[0], 'qty': 1, 'line_total': PRODUCTS[0]['price']}]
            total = PRODUCTS[0]['price']
        last_order = {'items': items, 'total': total, 'customer_name': 'Guest', 'order_type': 'Pickup'}

    primary_product = last_order['items'][0]

    ph.capture(distinct_id=uid, event='completed_purchase', properties={
        'order_id':   order_id,
        'product_id': primary_product['id'],
        'revenue':    last_order['total'],
    })

    session.pop('cart', None)

    return render_template(
        'confirmation.html',
        uid=uid,
        order=last_order,
        order_id=order_id,
    )


@app.route('/reset')
def reset():
    session.clear()
    return redirect(url_for('home'))


@app.route('/storybook')
def storybook():
    uid = get_uid()
    return render_template('storybook.html', uid=uid)


@app.route('/auth', methods=['GET', 'POST'])
def auth():
    uid = get_uid()
    mode = request.args.get('mode', 'signin')

    if request.method == 'POST':
        action = request.form.get('action', 'signin')
        email = request.form.get('email', '').strip()
        name = request.form.get('name', '').strip()

        if not name:
            name = email.split('@')[0].replace('.', ' ').title() if email else 'Soup Lover'

        session['user'] = {
            'name': name,
            'email': email,
        }

        ph.capture(distinct_id=uid, event='$identify', properties={
            '$set': {
                'name': name,
                'email': email,
                'course': 'CSI3210',
            }
        })
        ph.capture(distinct_id=uid, event='user_authenticated', properties={
            'method': action,
            'email': email,
        })

        next_url = request.args.get('next') or url_for('products')
        return redirect(next_url)

    ph.capture(distinct_id=uid, event='page_view', properties={'page': 'auth', 'mode': mode})
    return render_template('auth.html', uid=uid, mode=mode)


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)