import random
from app import app as flask_app, db, Product, Location, ProductMovement, generate_id


def wipe_and_seed():
    with flask_app.app_context():
        db.drop_all()
        db.create_all()

        # Create products
        products = []
        for name in ["Product A", "Product B", "Product C", "Product D"]:
            p = Product(product_id=generate_id(), name=name)
            db.session.add(p)
            products.append(p)

        # Create locations
        locations = []
        for name in ["Location X", "Location Y", "Location Z", "Location W"]:
            l = Location(location_id=generate_id(), name=name)
            db.session.add(l)
            locations.append(l)

        db.session.commit()

        # Ensure some initial stock by moving into random locations
        for p in products:
            for _ in range(2):
                to_loc = random.choice(locations)
                qty = random.randint(5, 20)
                m = ProductMovement(
                    movement_id=generate_id(),
                    product_id=p.product_id,
                    from_location=None,
                    to_location=to_loc.location_id,
                    qty=qty,
                )
                db.session.add(m)

        # Additional random movements (including transfers)
        for _ in range(20):
            p = random.choice(products)
            move_type = random.choice(["in", "out", "transfer"])  # into, out of, transfer
            if move_type == "in":
                to_loc = random.choice(locations)
                qty = random.randint(1, 10)
                m = ProductMovement(
                    movement_id=generate_id(),
                    product_id=p.product_id,
                    from_location=None,
                    to_location=to_loc.location_id,
                    qty=qty,
                )
                db.session.add(m)
            elif move_type == "out":
                from_loc = random.choice(locations)
                qty = random.randint(1, 5)
                m = ProductMovement(
                    movement_id=generate_id(),
                    product_id=p.product_id,
                    from_location=from_loc.location_id,
                    to_location=None,
                    qty=qty,
                )
                db.session.add(m)
            else:  # transfer
                from_loc, to_loc = random.sample(locations, 2)
                qty = random.randint(1, 7)
                m = ProductMovement(
                    movement_id=generate_id(),
                    product_id=p.product_id,
                    from_location=from_loc.location_id,
                    to_location=to_loc.location_id,
                    qty=qty,
                )
                db.session.add(m)

        db.session.commit()
        print("Seed complete.")


if __name__ == "__main__":
    wipe_and_seed()
