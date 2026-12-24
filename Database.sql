create database employees_db;
use employees_db;

create table employees(
id int auto_increment primary key,
employee_code varchar(20) unique not null,
first_name varchar(100) not null,
last_name varchar(100) not null,
email varchar(150) not null unique,
phone varchar(20) not null,
date_of_birth date not null,
gender varchar(20),
designation varchar(100) not null,
date_of_joining date not null,
employment_type varchar(50) not null ,
employment_status varchar(30) not null,
salary decimal(12,2) not null,
address text,
created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
