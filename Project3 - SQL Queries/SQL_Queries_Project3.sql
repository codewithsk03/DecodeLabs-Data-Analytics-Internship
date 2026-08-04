-- Project 3: SQL Data Analysis
-- Dataset: Cleaned ecommerce orders from Project 1
-- Table name used in SQLite: orders

-- 01_preview_orders: Preview the cleaned orders table
SELECT OrderID, Date, CustomerID, Product, Quantity, UnitPrice,
                   PaymentMethod, OrderStatus, TotalPrice
            FROM orders
            LIMIT 10;

-- 02_overall_summary: Overall business summary
SELECT
                COUNT(*) AS TotalOrders,
                ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                ROUND(AVG(TotalPrice), 2) AS AverageOrderValue,
                ROUND(MIN(TotalPrice), 2) AS MinimumOrderValue,
                ROUND(MAX(TotalPrice), 2) AS MaximumOrderValue
            FROM orders;

-- 03_product_revenue: Product-wise revenue and order count
SELECT Product, COUNT(*) AS TotalOrders, SUM(Quantity) AS QuantitySold,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                   ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY Product
            ORDER BY TotalRevenue DESC;

-- 04_monthly_revenue: Monthly revenue trend
SELECT strftime('%Y-%m', Date) AS Month, COUNT(*) AS TotalOrders,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                   ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY strftime('%Y-%m', Date)
            ORDER BY Month;

-- 05_order_status_summary: Order status summary
SELECT OrderStatus, COUNT(*) AS TotalOrders,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                   ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY OrderStatus
            ORDER BY TotalOrders DESC;

-- 06_payment_method_summary: Payment method summary
SELECT PaymentMethod, COUNT(*) AS TotalOrders,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                   ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY PaymentMethod
            ORDER BY TotalOrders DESC;

-- 07_high_value_orders: High value orders
SELECT OrderID, Date, CustomerID, Product, Quantity, UnitPrice,
                   PaymentMethod, OrderStatus, TotalPrice
            FROM orders
            WHERE TotalPrice > 3000
            ORDER BY TotalPrice DESC;

-- 08_delivered_orders: Delivered orders only
SELECT OrderID, Date, Product, Quantity, TotalPrice, PaymentMethod
            FROM orders
            WHERE OrderStatus = 'Delivered'
            ORDER BY Date;

-- 09_referral_source_performance: Referral source performance
SELECT ReferralSource, COUNT(*) AS TotalOrders,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                   ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY ReferralSource
            ORDER BY TotalRevenue DESC;

-- 10_coupon_usage_analysis: Coupon usage analysis
SELECT
                CASE WHEN CouponCode = 'NO_COUPON' THEN 'No Coupon'
                     ELSE 'Coupon Used'
                END AS CouponUsage,
                COUNT(*) AS TotalOrders,
                ROUND(SUM(TotalPrice), 2) AS TotalRevenue,
                ROUND(AVG(TotalPrice), 2) AS AverageOrderValue
            FROM orders
            GROUP BY CASE WHEN CouponCode = 'NO_COUPON' THEN 'No Coupon'
                          ELSE 'Coupon Used'
                     END
            ORDER BY TotalOrders DESC;

-- 11_high_revenue_products: Products with revenue above 180000
SELECT Product, COUNT(*) AS TotalOrders,
                   ROUND(SUM(TotalPrice), 2) AS TotalRevenue
            FROM orders
            GROUP BY Product
            HAVING SUM(TotalPrice) > 180000
            ORDER BY TotalRevenue DESC;
