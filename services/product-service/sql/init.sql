IF OBJECT_ID('Products', 'U') IS NULL
BEGIN
    CREATE TABLE Products (
        id INT IDENTITY(1,1) PRIMARY KEY,
        name NVARCHAR(100) NOT NULL,
        description NVARCHAR(500),
        price DECIMAL(10,2) NOT NULL
    );
END;

INSERT INTO Products (name, description, price)
VALUES
    ('Laptop', 'Developer Laptop', 1200.00),
    ('Keyboard', 'Mechanical Keyboard', 80.00),
    ('Mouse', 'Wireless Mouse', 40.00);
    