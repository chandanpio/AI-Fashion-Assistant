import { BarChart, Bar, LineChart, Line, PieChart, Pie, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell } from "recharts";

type Props = {
  chart_type: "bar" | "line" | "pie" | "area";
  data: Array<Record<string, any>>;
  title?: string;
  x_axis?: string;
  colors?: string[];
};

export function ChartBlock({ chart_type, data, title, x_axis, colors }: Props) {
  const defaultColors = colors || ["#3b82f6", "#ef4444", "#10b981", "#f59e0b", "#8b5cf6"];

  if (!data || data.length === 0) {
    return <div className="text-gray-900 font-medium">No data available for chart</div>;
  }

  const chartProps = {
    data,
    margin: { top: 10, right: 30, left: 0, bottom: 0 },
  };

  return (
    <div className="flex flex-col gap-2">
      {title && <h3 className="text-lg font-semibold text-gray-950">{title}</h3>}
      
      <ResponsiveContainer width="100%" height={300}>
        {chart_type === "bar" ? (
          <BarChart {...chartProps}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={x_axis || "name"} />
            <YAxis />
            <Tooltip />
            <Legend />
            {Object.keys(data[0]).map((key, idx) => (
              key !== (x_axis || "name") && (
                <Bar key={key} dataKey={key} fill={defaultColors[idx % defaultColors.length]} />
              )
            ))}
          </BarChart>
        ) : chart_type === "line" ? (
          <LineChart {...chartProps}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={x_axis || "name"} />
            <YAxis />
            <Tooltip />
            <Legend />
            {Object.keys(data[0]).map((key, idx) => (
              key !== (x_axis || "name") && (
                <Line key={key} type="monotone" dataKey={key} stroke={defaultColors[idx % defaultColors.length]} />
              )
            ))}
          </LineChart>
        ) : chart_type === "pie" ? (
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name">
              {data.map((item, idx) => (
                <Cell key={`${item.name || 'cell'}-${idx}`} fill={defaultColors[idx % defaultColors.length]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        ) : (
          <AreaChart {...chartProps}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={x_axis || "name"} />
            <YAxis />
            <Tooltip />
            <Legend />
            {Object.keys(data[0]).map((key, idx) => (
              key !== (x_axis || "name") && (
                <Area key={key} type="monotone" dataKey={key} stackId="a" fill={defaultColors[idx % defaultColors.length]} />
              )
            ))}
          </AreaChart>
        )}
      </ResponsiveContainer>
    </div>
  );
}
