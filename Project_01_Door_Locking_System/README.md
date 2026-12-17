# Employee Door Locking Access Management System

An admin-only web application to view employees, control door access, and add or edit employee records.

## Technologies
- Angular 22 (standalone components, signals, router, reactive forms)
- TypeScript, HTML, CSS
- Browser localStorage for saving data
- Poppins and Pinyon Script fonts from Google Fonts (system fonts are used without internet)

## Setup and run
Requires Node.js 22.22.3 or later.

    npm install
    npm start

Then open http://localhost:4200.

## Login
No login screen. The whole application is the admin panel.

## Features
- Dashboard: total employees, allowed, denied, registered RFID cards
- Employee list with search (name or employee ID) and filters (department, access status)
- View employee details; add and edit employees
- Enable or disable door access, with confirmation
- Required-field validation and duplicate checks for Employee ID and RFID
- Success and error messages, confirmation, saving and empty states
- Access history with a result filter
- Layout adapts to desktop, tablet and mobile

## Folder structure
    src/app/models     data types
    src/app/data       sample data
    src/app/services   shared data and actions
    src/app/shared     reusable components
    src/app/pages      one folder per screen

## Limitations and simulations
- Frontend only: there is no backend or database. Data is stored in this browser.
- No RFID reader or door controller is connected.
- Access history is fixed sample data.
- Saving shows a short simulated delay, standing in for a server request.
- The existing punch-in/punch-out system is not touched.

To restore the sample data, clear the site's local storage and refresh.

## Design

The look is inspired by the "Chinese Ink Wash" film style described in Lemo-Opuscar by Lemomo (LemoLab), https://github.com/lemomo-ai/lemo-opuscar. The CSS and artwork here were written for this project; no files from that repository are included.
