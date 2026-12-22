# Source code flow
1. React `useEffect` requests `/api/products`.
2. Nginx proxies it to Product Service by Kubernetes DNS.
3. React groups cart units and posts `/api/orders`.
4. Order Service validates products and reserves Inventory.
5. Order Service publishes `OrderCreated` to Redis or Azure Service Bus.
6. Notification Worker consumes and logs the event.
