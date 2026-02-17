-- fiftyville.db investigation log
-- Solving the mystery of the stolen CS50 duck

-- First, let's check the schema and understand the data structure
-- .schema

-- Step 1: Find the crime scene report for July 28, 2025 on Humphrey Street
-- This will tell us details about the theft
SELECT * FROM crime_scene_reports
WHERE year = 2025 AND month = 7 AND day = 28 AND street = 'Humphrey Street';

-- Step 2: Check for interviews on July 28, 2025
-- The description mentions witnesses were interviewed
SELECT * FROM interviews
WHERE year = 2025 AND month = 7 AND day = 28;

-- Step 3: Look for people with suspicious activity
-- Check who accessed the courthouse on the day of the theft
SELECT * FROM courthouse_security_logs
WHERE year = 2025 AND month = 7 AND day = 28
ORDER BY hour, minute;

-- Step 4: Check ATM transactions on the day of the theft
-- Criminals often withdraw money before fleeing
SELECT * FROM atm_transactions
WHERE year = 2025 AND month = 7 AND day = 28;

-- Step 5: Match ATM transactions to people through bank accounts
SELECT people.name, people.license_plate, people.phone_number, atm_transactions.amount
FROM atm_transactions
JOIN bank_accounts ON atm_transactions.account_number = bank_accounts.account_number
JOIN people ON bank_accounts.person_id = people.id
WHERE atm_transactions.year = 2025 AND atm_transactions.month = 7 AND atm_transactions.day = 28;

-- Step 6: Check phone calls on the day of theft and after
-- The thief likely called an accomplice
SELECT * FROM phone_calls
WHERE (year = 2025 AND month = 7 AND day = 28)
   OR (year = 2025 AND month = 7 AND day = 29)
ORDER BY year, month, day, hour, minute;

-- Step 7: Check which people were at the courthouse on the day of theft
SELECT people.name, people.license_plate, courthouse_security_logs.activity, courthouse_security_logs.hour
FROM courthouse_security_logs
JOIN people ON courthouse_security_logs.license_plate = people.license_plate
WHERE courthouse_security_logs.year = 2025 AND courthouse_security_logs.month = 7 AND courthouse_security_logs.day = 28
ORDER BY courthouse_security_logs.hour;

-- Step 8: Check flights leaving on July 29, 2025
-- The thief escaped by flight the day after the theft
SELECT airports1.city AS origin, airports2.city AS destination, flights.hour, flights.minute
FROM flights
JOIN airports AS airports1 ON flights.origin_airport_id = airports1.id
JOIN airports AS airports2 ON flights.destination_airport_id = airports2.id
WHERE flights.year = 2025 AND flights.month = 7 AND flights.day = 29
ORDER BY flights.hour;

-- Step 9: Check who was on the morning flight to Los Angeles
SELECT people.name, people.license_plate, flights.hour, airports.city
FROM passengers
JOIN people ON passengers.passport_number = people.passport_number
JOIN flights ON passengers.flight_id = flights.id
JOIN airports ON flights.destination_airport_id = airports.id
WHERE flights.year = 2025 AND flights.month = 7 AND flights.day = 29 AND airports.city = 'Los Angeles';

-- Step 10: Find phone call connections to identify accomplice
-- The accomplice would have called the thief or the thief called the accomplice
SELECT people1.name AS caller, people2.name AS receiver, phone_calls.duration
FROM phone_calls
JOIN people AS people1 ON phone_calls.caller = people1.phone_number
JOIN people AS people2 ON phone_calls.receiver = people2.phone_number
WHERE (phone_calls.year = 2025 AND phone_calls.month = 7 AND phone_calls.day = 28)
   OR (phone_calls.year = 2025 AND phone_calls.month = 7 AND phone_calls.day = 29);

-- Step 11: Match flight passenger to people who had suspicious activity
SELECT people.name, passengers.flight_id, flights.hour, airports.city
FROM passengers
JOIN people ON passengers.passport_number = people.passport_number
JOIN flights ON passengers.flight_id = flights.id
JOIN airports ON flights.destination_airport_id = airports.id
WHERE flights.year = 2025 AND flights.month = 7 AND flights.day = 29;
