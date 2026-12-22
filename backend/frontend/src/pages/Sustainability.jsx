
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import API from "../services/api";
import "./Sustainability.css";

function Sustainability() {
  const navigate = useNavigate();

  const user = JSON.parse(localStorage.getItem("user"));

  const [data, setData] = useState({
    sustainability_score: 0,
    average_calories: 0,
    weight_score: 0,
    calorie_score: 0,
    total_records: 0,
    tips: [],
  });

  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) {
      navigate("/login");
      return;
    }

    fetchScore();
  }, []);

  // Fetch Weight History and Calories History
  const fetchScore = async () => {
    try {
      const response = await API.get(`/tracking/${user.id}`);

      const history = response.data;

      if (!history || history.length === 0) {
        setData({
          sustainability_score: 0,
          average_calories: 0,
          weight_score: 0,
          calorie_score: 0,
          total_records: 0,
          tips: [
            "📝 Start adding your weight and calorie records.",
            "🥗 Maintain regular and balanced meals.",
            "💧 Drink enough water every day.",
          ],
        });

        return;
      }

      // Calculate Average Calories
      const calorieRecords = history
        .filter(record => Number(record.calories) > 0)
        .map(record => Number(record.calories));

      const totalCalories = calorieRecords.reduce(
        (sum, calories) => sum + calories,
        0
      );

      const averageCalories =
        calorieRecords.length > 0
          ? Math.round(totalCalories / calorieRecords.length)
          : 0;

      // Calculate Weight Consistency Score
      const weights = history
        .filter(record => Number(record.weight) > 0)
        .map(record => Number(record.weight));

      let weightScore = 0;

      if (weights.length > 0) {
        const averageWeight =
          weights.reduce((sum, weight) => sum + weight, 0) /
          weights.length;

        const variation =
          Math.max(...weights) - Math.min(...weights);

        weightScore = Math.max(
          0,
          Math.min(
            100,
            100 - (variation / averageWeight) * 100
          )
        );
      }

      // Calculate Calorie Score
      // 2000 kcal is only an illustrative reference.
      let calorieScore = 0;

      if (averageCalories > 0) {
        calorieScore = Math.max(
          0,
          100 -
            (Math.abs(averageCalories - 2000) / 2000) * 100
        );
      }

      // Combine Weight and Calories Scores
      let sustainabilityScore = 0;

      if (weights.length > 0 && calorieRecords.length > 0) {
        sustainabilityScore = Math.round(
          (weightScore * 0.5) + (calorieScore * 0.5)
        );
      } else if (weights.length > 0) {
        sustainabilityScore = Math.round(weightScore);
      } else if (calorieRecords.length > 0) {
        sustainabilityScore = Math.round(calorieScore);
      }

      // Generate Personalized Health Tips
      const tips = [];

      if (weights.length > 1) {
        const variation =
          Math.max(...weights) - Math.min(...weights);

        if (variation > 5) {
          tips.push(
            "⚖️ Your recorded weight has changed noticeably. Monitor your weight regularly and maintain balanced meals."
          );
        } else {
          tips.push(
            "👍 Your recorded weight has been relatively consistent. Continue maintaining healthy habits."
          );
        }
      } else {
        tips.push(
          "⚖️ Add more weight records over time to understand your weight trend."
        );
      }

      if (averageCalories > 0 && averageCalories < 1500) {
        tips.push(
          "🍎 Your average calorie intake is relatively low. Make sure you eat enough nutritious food for your individual needs."
        );
      } else if (averageCalories > 2500) {
        tips.push(
          "🥗 Review your food portions and maintain a balanced diet according to your individual calorie requirements."
        );
      } else if (averageCalories > 0) {
        tips.push(
          "🍽️ Continue tracking your daily calories and eating balanced meals."
        );
      } else {
        tips.push(
          "📊 Add calorie records to receive personalized nutrition suggestions."
        );
      }

      if (sustainabilityScore >= 90) {
        tips.push(
          "🌟 Excellent progress! Continue your healthy eating and lifestyle habits."
        );
      } else if (sustainabilityScore >= 75) {
        tips.push(
          "💪 Very good progress! Try to maintain consistency in your daily routine."
        );
      } else if (sustainabilityScore >= 60) {
        tips.push(
          "🌱 You are making progress. Focus on improving your nutrition and daily habits."
        );
      } else {
        tips.push(
          "❤️ Give attention to your eating routine and regularly monitor your health records."
        );
      }

      tips.push(
        "💧 Drink enough water and maintain a regular sleep schedule."
      );

      setData({
        sustainability_score: sustainabilityScore,
        average_calories: averageCalories,
        weight_score: Math.round(weightScore),
        calorie_score: Math.round(calorieScore),
        total_records: history.length,
        tips: tips,
      });

    } catch (error) {
      console.log("Sustainability Error:", error);
      alert("Unable to load Sustainability Score");
    } finally {
      setLoading(false);
    }
  };

  // Sustainability Status
  const getStatus = () => {
    const score = data.sustainability_score;

    if (score >= 90) return "Excellent";
    if (score >= 75) return "Very Good";
    if (score >= 60) return "Good";
    if (score >= 40) return "Average";

    return "Needs Improvement";
  };

  // Display Stars
  const getStars = () => {
    const score = data.sustainability_score;

    if (score >= 90) return "★★★★★";
    if (score >= 75) return "★★★★☆";
    if (score >= 60) return "★★★☆☆";
    if (score >= 40) return "★★☆☆☆";

    return "★☆☆☆☆";
  };

  if (loading) {
    return (
      <div className="sustainability-page">
        <div className="sustainability-overlay">
          <div className="sustainability-card">
            <h2>Calculating Sustainability Score...</h2>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="sustainability-page">
      <div className="sustainability-overlay">

        <div className="sustainability-card">

          <h1>🥗 NutriGuardian AI</h1>

          <h2>🌱 Sustainability Score</h2>

          <div className="score-circle">
            {data.sustainability_score}
          </div>

          <h3 className="status">
            {getStatus()}
          </h3>

          <div className="stars">
            {getStars()}
          </div>

          <div className="info-box">

            <p>🔥 Average Calories</p>

            <h2>
              {data.average_calories} kcal
            </h2>

            <p>⚖️ Weight Score</p>

            <h2>
              {data.weight_score}/100
            </h2>

            <p>🍎 Calorie Score</p>

            <h2>
              {data.calorie_score}/100
            </h2>

            <p>📊 Total Tracking Records</p>

            <h2>
              {data.total_records}
            </h2>

          </div>

          <div className="tips">

            <h3>🌿 Personalized Health Tips</h3>

            <ul>
              {data.tips.map((tip, index) => (
                <li key={index}>
                  {tip}
                </li>
              ))}
            </ul>

          </div>

          <button
            className="back-btn"
            onClick={() => navigate("/dashboard")}
          >
            ← Back to Dashboard
          </button>

        </div>

      </div>
    </div>
  );
}

export default Sustainability;
