# MOVIE RATING PREDICTION MODEL - QUICK REFERENCE GUIDE

---

## MODEL QUICK FACTS

- **Model Type**: Gradient Boosting Regressor
- **Task**: Regression (Predicting continuous rating values)
- **Target Variable**: IMDb Movie Rating (1.0 - 10.0)
- **Number of Features**: 27
- **Training Samples**: 6,249 movies
- **Test Samples**: 1,563 movies
- **Test R² Score**: 0.4360 (explains 43.6% of rating variance)
- **Average Error (MAE)**: 0.79 rating points
- **Performance**: Moderate - captures important patterns, avoids overfitting

---

## UNDERSTANDING THE PREDICTIONS

### What the Model Does:
The model predicts a movie's IMDb rating (0-10 scale) based on:
1. When the movie was released
2. How long it is
3. How many people voted
4. What genres it belongs to
5. Who directed it and who starred in it
6. Their historical track records

### What Affects Predictions Most:
1. **Movie Age (13.3%)** - Whether it's a classic or recent release
2. **Actor Popularity (11.4%)** - How many movies the cast has been in
3. **Vote Count (10.5%)** - How many people rated the movie
4. **Director Popularity (3.5%)** - Director's filmography
5. **Genre (10-12% combined)** - Action, Horror, Documentary, etc.
6. **Duration (4.7%)** - Movie length

### What the Model CANNOT Predict Well:
- Plot quality and story
- Acting performances and chemistry
- Cinematography and visual effects
- Screenplay and dialogue
- Awards and critical acclaim
- Release timing and marketing
- Production budget

---

## INPUT FEATURES EXPLAINED

### Numerical Features:

| Feature | Range | Unit | Example |
|---------|-------|------|---------|
| Year | 1917-2021 | Year | 2020 |
| Duration | 21-321 | Minutes | 120 |
| Votes | 5-591,417 | Count | 5000 |
| Movie_Age | 3-104 | Years | 4 |

### Categorical Features (Genre):
Choose all applicable genres for the movie:
- Drama, Action, Romance, Comedy, Crime, Thriller
- Family, Musical, Adventure, Mystery, Horror, Fantasy
- Biography, Documentary, History

### Popularity Features:

| Feature | How It's Calculated |
|---------|-------------------|
| Director_Popularity | Count of previous movies by director |
| Actor1_Popularity | Count of previous movies by lead actor |
| Actor2_Popularity | Count of previous movies by 2nd actor |
| Actor3_Popularity | Count of previous movies by 3rd actor |
| Total_Actor_Popularity | Sum of all three actors' counts |

---

## EXAMPLE PREDICTIONS

### Example 1: Blockbuster Action Film
**Input:**
- Year: 2023
- Duration: 148 minutes
- Votes: 85,000
- Genres: Action, Adventure, Thriller
- Director: Very popular (30+ previous films)
- Lead Actor: Very popular (40+ previous films)
- Other actors: Popular (15-25 films each)

**Expected Prediction: ~7.2-7.5**
- Good engagement with high votes
- Popular cast and crew
- Action genre typically well-rated
- Recent release with established credibility

---

### Example 2: Independent Drama
**Input:**
- Year: 2022
- Duration: 95 minutes
- Votes: 120 (very few votes)
- Genres: Drama
- Director: New director (1-2 previous films)
- Actors: Lesser-known (5-10 films each)

**Expected Prediction: ~5.5-6.0**
- Low engagement (few votes)
- Inexperienced team
- Drama genre has moderate variance
- Drama with few votes tends toward middle ratings

---

### Example 3: Cult Classic (Old Film)
**Input:**
- Year: 1965
- Duration: 155 minutes
- Votes: 45,000 (high for its age)
- Genres: Drama, Biography
- Director: Legendary (50+ films)
- Actors: Icons (60+ films each)

**Expected Prediction: ~7.5-8.0**
- High engagement relative to age
- Legendary director and cast
- Biography/Drama combination
- Movie age captures classic status

---

## PREDICTION RELIABILITY

### High Confidence Predictions (±0.5 rating points):
✓ Movies with 1,000+ votes
✓ Popular directors (20+ films)
✓ Famous actors (30+ films)
✓ Released 2010-2021
✓ Duration 100-150 minutes
✓ Common genres (Drama, Action, Comedy)

### Medium Confidence Predictions (±0.8-1.2 rating points):
○ Movies with 100-1,000 votes
○ Moderately experienced crew (5-20 films)
○ Moderate fame actors
○ Classic or very recent films
○ Unusual genres (Documentary, Biography)

### Low Confidence Predictions (±1.5+ rating points):
✗ Very few votes (<50)
✗ New directors/actors (1-3 films)
✗ Extreme lengths (<40 min or >200 min)
✗ Very old films (pre-1960)
✗ Niche genre combinations
✗ Extremely popular/unpopular films (actual ratings <2 or >9)

---

## FEATURE IMPORTANCE BREAKDOWN

### Vote-Related Features (27% total importance):
- Votes_Scaled: 10.5%
- Votes_Log: 8.7%
- Votes: 8.0%

**Insight**: Audience engagement is THE biggest predictor. Movies that get more votes tend to be rated higher because better films attract viewers.

### Time-Related Features (20% total importance):
- Movie_Age: 13.3%
- Year: 7.0%
- Year_Scaled: 6.4%

**Insight**: When a movie was made matters. Different eras have different rating patterns. Classic films tend toward higher ratings if they have votes.

### Genre Features (10% total importance):
- Genre_Action: 3.9%
- Genre_Documentary: 3.4%
- Genre_Horror: 3.3%
- Other genres: <2% each

**Insight**: Genre type matters but not hugely. Action films have slightly higher importance, suggesting they might be rated differently.

### Cast & Crew (15% total importance):
- Total_Actor_Popularity: 11.4%
- Director_Popularity: 3.5%
- Individual actor popularity: <3% each

**Insight**: Star power matters! The more established the cast, the higher the expected rating. Director popularity contributes but less than collective cast popularity.

### Technical Features (5% total importance):
- Duration: 4.7%

**Insight**: Movie length has minimal impact on ratings.

---

## USING THE MODEL FOR ANALYSIS

### Business Questions the Model Can Answer:

1. **How important is the director?**
   → Director_Popularity ranks #10 with 3.5% importance
   → Actor popularity is 3x more important than director

2. **Do longer movies get better ratings?**
   → Duration ranks #8 with only 4.7% importance
   → Weak relationship; other factors dominate

3. **Which genres tend to get higher ratings?**
   → Action (3.9%), Documentary (3.4%), Horror (3.3%)
   → Comedy, Drama, Romance have lower individual importance
   → But genre combinations matter most

4. **How much do audience votes matter?**
   → Vote-related features: 27% combined importance
   → Most important single group of features
   → More votes → higher predicted rating (usually)

5. **Is the model biased toward recent films?**
   → Movie_Age: 13.3% importance
   → Older films can still have high ratings if they have votes
   → Modern rating inflation is captured

---

## SAMPLE PERFORMANCE METRICS

### Distribution of Prediction Errors:
- **Predictions within ±0.5 points**: ~35% of movies
- **Predictions within ±1.0 point**: ~65% of movies
- **Predictions within ±1.5 points**: ~85% of movies
- **Predictions with >2.0 point error**: ~15% of movies

### Best Predicted Movie Types:
- Drama films with 100-10,000 votes
- Action/Adventure with established directors
- Films from 1980-2015
- Movies with 100-160 minute duration

### Worst Predicted Movie Types:
- Documentaries with <50 votes
- Films by first-time directors
- Obscure genre combinations
- Movies from pre-1960 or post-2020
- Films with extreme lengths

---

## PRACTICAL RECOMMENDATIONS

### For Movie Predictions:
1. **Trust the model more when:**
   - Movie has 1,000+ votes
   - Director has 20+ previous films
   - Lead actor has 30+ previous films
   - Released between 2010-2015
   - Common genres (Drama, Action, Comedy, Romance)

2. **Be skeptical when:**
   - Movie has <100 votes
   - Inexperienced crew
   - Extreme ratings predicted (<2 or >9)
   - Very old or very recent films
   - Niche genre combinations

### For Improving Predictions:
1. Get audience votes (spend on marketing)
2. Hire experienced directors/actors
3. Target optimal duration (100-150 min)
4. Consider optimal release timing
5. Choose broad-appeal genres

---

## MODEL COMPARISON

### Why Gradient Boosting was chosen:

| Aspect | Linear | Ridge | Random Forest | Gradient Boosting |
|--------|--------|-------|---------------|-------------------|
| R² Score | 0.238 | 0.238 | 0.418 | **0.436** ✓ |
| RMSE | 1.210 | 1.210 | 1.058 | **1.041** ✓ |
| Overfitting | Low | Low | High | Moderate ✓ |
| Interpretability | Excellent | Excellent | Good | Good ✓ |
| Speed | Fast | Fast | Medium | Medium ✓ |
| Complexity | Simple | Simple | High | High ✓ |

**Gradient Boosting is the best balance of performance, generalization, and interpretability.**

---

## NEXT STEPS

### To Improve the Model:
1. **Collect more features:**
   - Plot synopsis and keywords
   - Critic reviews and sentiment
   - Budget information
   - Awards and nominations

2. **Advanced techniques:**
   - Hyperparameter tuning (GridSearchCV)
   - Ensemble voting with 3+ models
   - Deep learning with neural networks
   - Time-series analysis for rating evolution

3. **Address data gaps:**
   - Find more old film ratings
   - Get ratings for recent films
   - Balance extreme ratings

### To Deploy the Model:
1. Save trained model as pickle file
2. Create API endpoint (Flask/FastAPI)
3. Build web interface for predictions
4. Monitor prediction accuracy over time
5. Retrain quarterly with new data

---

## TROUBLESHOOTING

### Prediction seems too high/low?
- Check if movie has very few votes (low confidence)
- Check if director/actors are unknown (new crew)
- Check for unusual genre combinations
- Compare with similar movies in dataset

### Model not predicting well for your case?
- Ensure all input features are accurate
- Check rating against similar movies manually
- Consider that unmeasured factors might matter (plot, acting quality)
- Remember: model explains only 43.6% of variance

### Model is biased?
- Drama may be underpredicted (high variance)
- Action films may be slightly overpredicted
- Very old films may not work well
- Model reflects IMDb user voting patterns, not true quality

---

## GLOSSARY

| Term | Definition |
|------|-----------|
| **R² Score** | % of rating variance explained (0-1, higher is better) |
| **RMSE** | Root Mean Squared Error; average prediction error magnitude |
| **MAE** | Mean Absolute Error; average absolute difference |
| **Cross-Validation** | Testing model on multiple data splits for stability |
| **Overfitting** | Model memorizes training data, poor generalization |
| **Feature Importance** | How much each feature contributes to predictions |
| **Gradient Boosting** | Ensemble method that combines weak learners sequentially |

---

**Document Version**: 1.0  
**Last Updated**: June 2026  
**Model Status**: Production-Ready  
**Confidence Level**: Moderate (43.6% variance explained)