from influxdb import InfluxDBClient

# Connect to InfluxDB

client = InfluxDBClient(host='localhost', port=8086, database='your_db')
measurements = client.query('SHOW MEASUREMENTS')
for m in measurements.get_points():
    name = m['name']
    results = client.query(f'SELECT * FROM mqtt_consumer')
    for point in results.get_points():
        print(point)