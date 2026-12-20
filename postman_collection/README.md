# Postman Collection for API Testing

The `QRKot_2.postman_collection.json` file contains a Postman collection — a set of prepared requests for testing the API.

## Preparing the Project to Run the Collection

1. Ensure that the virtual environment is set up and activated, and the project dependencies are installed.
2. Create an empty database:
    - Delete the existing database file (if any) or move/rename it if you need to keep the current database;
    - Apply migrations: `alembic upgrade head`;
    - Create a superuser: run the `python setup_for_postman.py` script located in the project root.
3. Start the development web server.

The superuser creation script uses the `create_user` function from the `app/core/init_db.py` module. If your code does not have this function, create a superuser with the following credentials:
email: `root@admin.ru`
password: `root`

*After preparing the project, make a copy of the database file: it may come in handy for re-running the collection.*

## Importing the Collection into Postman

1. Launch Postman.
2. In the top-left corner, click `File` -> `Import`.
3. In the pop-up window, you will be prompted to drag and drop the collection file or select it using your file manager.
Upload the `QRKot_2.postman_collection.json` file into Postman.

## Running the Collection

1. After completing the previous steps, the imported collection will appear in the `Collections` tab on the left side of the Postman window.
Hover over it, click the three dots next to the collection name, and select `Run collection` from the dropdown menu. The list of collection requests will appear in the center of the screen,
and the run configuration menu will appear on the right side.
2. In the right-hand menu, enable `Persist responses for a session` — this will allow you to inspect the API responses after the collection finishes running.
3. Click the `Run <collection name>` button.
4. The results of the collection run and tests will be displayed in the center of the screen. You can filter out failed tests by switching to the `Failed` tab.
Click on a test to view the details of the executed request and the received response.

## Re-running the Collection

1. Replace the current database file with the previously created backup copy, or set up the database from scratch following the instructions in the [Preparing the Project to Run the Collection](#preparing-the-project-to-run-the-collection) section.
2. Start the development web server.

## Note

The requests in the collection are designed to be executed sequentially in the order defined in the collection. If requests are run manually out of order, proper test execution is not guaranteed.

## Postman Developer Limitations

The free version of Postman has a technical limitation: you can run collections unrestrictedly 25 times per month.  
Once this limit is exhausted, Postman won't turn into a pumpkin: it will still run collections, though execution may occasionally be paused for 30 seconds (sometimes twice in a row), during which a prompt to purchase the paid version will appear in the interface.  
You can purchase a paid plan, or simply continue using the free version while occasionally pausing to view ads.

There are no restrictions on sending individual requests.
