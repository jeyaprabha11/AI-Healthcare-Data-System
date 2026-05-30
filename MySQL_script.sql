use healthcare_db;
select * from patient_data;
-- TRUNCATE TABLE patient_data;

select avg(billing_amount) from patient_data;

SELECT Insurance_Provider, SUM(Billing_Amount) AS total_revenue
FROM patient_data
GROUP BY Insurance_Provider;

SELECT MAX(Insurance_Provider) AS max_insurance_provider_count
FROM patient_data;

