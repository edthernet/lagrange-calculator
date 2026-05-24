from flask import Flask, render_template, request

app = Flask(__name__)

def safe_parse_floats(input_str):
    """Safely extracts vectors from string variables."""
    if not input_str:
        raise ValueError("Input sequence fields cannot sit empty.")
    parts = [p.strip() for p in input_str.split(',')]
    if any(p == "" for p in parts):
        raise ValueError("Sequence error: contiguous commas or trailing spaces detected.")
    return [float(p) for p in parts]

def lagrange_interpolation(x_points, y_points, x_target):
    """Core logic calculating interpolation points manually and recording traces."""
    n = len(x_points)
    result = 0.0
    calculation_steps = []

    for i in range(n):
        numerator = 1.0
        denominator = 1.0

        for j in range(n):
            if i != j:
                numerator *= (x_target - x_points[j])
                denominator *= (x_points[i] - x_points[j])

        if denominator == 0:
            raise ZeroDivisionError("Aborted: Non-distinct target value detected inside dataset array.")

        li = numerator / denominator
        term_value = y_points[i] * li
        result += term_value

        # Formatted string tokens to pipe cleanly into our modern layout rows
        coeff_str = f"{li:.4f}"
        contrib_str = f"{y_points[i]} × {li:.4f} = {term_value:.4f}"
        calculation_steps.append((coeff_str, contrib_str))

    return result, calculation_steps

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    error = None
    steps = None
    inputs = {"x_inputs": "", "y_inputs": "", "target_x": ""}

    if request.method == 'POST':
        try:
            inputs["x_inputs"] = request.form.get('x_inputs', '')
            inputs["y_inputs"] = request.form.get('y_inputs', '')
            inputs["target_x"] = request.form.get('target_x', '')

            x_pts = safe_parse_floats(inputs["x_inputs"])
            y_pts = safe_parse_floats(inputs["y_inputs"])
            
            if len(x_pts) != len(y_pts):
                raise ValueError("Vector dimensional mismatch. Array counts must align.")
            if len(x_pts) < 2:
                raise ValueError("Dataset constraint deficiency: Minimum 2 points needed.")
            
            target_x = float(inputs["target_x"])

            result, steps = lagrange_interpolation(x_pts, y_pts, target_x)
            result = round(result, 6)

        except ValueError as e:
            error = str(e)
        except ZeroDivisionError as e:
            error = str(e)
        except Exception:
            error = "Fatal runtime failure parsing data blocks."

    return render_template('index.html', result=result, error=error, steps=steps, inputs=inputs)

if __name__ == '__main__':
    app.run(debug=True, port=5001) # shifted port slightly to avoid conflicts during system reboots