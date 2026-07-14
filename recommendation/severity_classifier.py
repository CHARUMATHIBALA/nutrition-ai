"""
Severity Classifier for Medical Conditions

Converts medical markers into severity levels for nutrition recommendations.
"""

class SeverityClassifier:
    """
    Classifies disease severity based on medical markers and lab values.
    """
    
    @staticmethod
    def classify_diabetes_severity(hba1c: float) -> str:
        """
        Classify diabetes severity based on HbA1c levels.
        
        Parameters:
        -----------
        hba1c : float
            HbA1c value in percentage
            
        Returns:
        --------
        str : Severity level (mild, moderate, severe, normal)
        """
        if hba1c < 5.7:
            return 'normal'
        elif hba1c < 7.0:
            return 'mild'
        elif hba1c <= 9.0:
            return 'moderate'
        else:
            return 'severe'
    
    @staticmethod
    def classify_hypertension_severity(systolic: float, diastolic: float) -> str:
        """
        Classify hypertension severity based on blood pressure.
        
        Parameters:
        -----------
        systolic : float
            Systolic blood pressure (mmHg)
        diastolic : float
            Diastolic blood pressure (mmHg)
            
        Returns:
        --------
        str : Severity level (mild, moderate, severe, normal)
        """
        # Use the higher of the two for classification
        bp_stage = max(systolic, diastolic * 1.5)  # Weight diastolic more heavily
        
        if systolic < 120 and diastolic < 80:
            return 'normal'
        elif systolic < 140 or diastolic < 90:
            return 'mild'
        elif systolic < 160 or diastolic < 100:
            return 'moderate'
        else:
            return 'severe'
    
    @staticmethod
    def classify_kidney_severity(egfr: float) -> str:
        """
        Classify kidney disease severity based on eGFR.
        
        Parameters:
        -----------
        egfr : float
            Estimated Glomerular Filtration Rate (mL/min/1.73m²)
            
        Returns:
        --------
        str : Severity level (mild, moderate, severe, normal)
        """
        if egfr >= 90:
            return 'normal'
        elif egfr >= 60:
            return 'mild'
        elif egfr >= 30:
            return 'moderate'
        elif egfr >= 15:
            return 'severe'
        else:
            return 'severe'  # Kidney failure
    
    @staticmethod
    def classify_heart_disease_severity(risk_score: float) -> str:
        """
        Classify heart disease severity based on risk score.
        
        Parameters:
        -----------
        risk_score : float
            Cardiovascular risk score (0-100 or percentage)
            
        Returns:
        --------
        str : Severity level (mild, moderate, severe, normal)
        """
        if risk_score < 10:
            return 'normal'
        elif risk_score < 20:
            return 'mild'
        elif risk_score < 30:
            return 'moderate'
        else:
            return 'severe'
    
    @staticmethod
    def classify_obesity_severity(bmi: float) -> str:
        """
        Classify obesity severity based on BMI.
        
        Parameters:
        -----------
        bmi : float
            Body Mass Index
            
        Returns:
        --------
        str : Severity level (mild, moderate, severe, normal)
        """
        if bmi < 25:
            return 'normal'
        elif bmi < 30:
            return 'mild'
        elif bmi < 35:
            return 'moderate'
        else:
            return 'severe'
    
    @classmethod
    def get_severity_from_markers(cls, disease: str, **markers) -> str:
        """
        Get severity level for a disease based on medical markers.
        
        Parameters:
        -----------
        disease : str
            Disease type (diabetes, hypertension, kidney, heart_disease, obesity)
        **markers : dict
            Medical markers for the disease
            
        Returns:
        --------
        str : Severity level
        """
        disease = disease.lower().replace(' ', '_')
        
        if disease == 'diabetes':
            hba1c = markers.get('hba1c')
            if hba1c is None:
                raise ValueError("HbA1c value required for diabetes classification")
            return cls.classify_diabetes_severity(hba1c)
        
        elif disease == 'hypertension':
            systolic = markers.get('systolic')
            diastolic = markers.get('diastolic')
            if systolic is None or diastolic is None:
                raise ValueError("Both systolic and diastolic BP required for hypertension classification")
            return cls.classify_hypertension_severity(systolic, diastolic)
        
        elif disease == 'kidney' or disease == 'kidney_disease':
            egfr = markers.get('egfr')
            if egfr is None:
                raise ValueError("eGFR value required for kidney disease classification")
            return cls.classify_kidney_severity(egfr)
        
        elif disease == 'heart' or disease == 'heart_disease':
            risk_score = markers.get('risk_score')
            if risk_score is None:
                raise ValueError("Risk score required for heart disease classification")
            return cls.classify_heart_disease_severity(risk_score)
        
        elif disease == 'obesity':
            bmi = markers.get('bmi')
            if bmi is None:
                raise ValueError("BMI value required for obesity classification")
            return cls.classify_obesity_severity(bmi)
        
        else:
            raise ValueError(f"Unknown disease: {disease}. Available: diabetes, hypertension, kidney, heart_disease, obesity")
    
    @classmethod
    def get_marker_ranges(cls, disease: str) -> dict:
        """
        Get the marker ranges for a disease.
        
        Parameters:
        -----------
        disease : str
            Disease type
            
        Returns:
        --------
        dict : Marker ranges and descriptions
        """
        disease = disease.lower().replace(' ', '_')
        
        ranges = {
            'diabetes': {
                'marker': 'HbA1c (%)',
                'normal': '< 5.7',
                'mild': '5.7 - 6.9',
                'moderate': '7.0 - 9.0',
                'severe': '> 9.0',
                'description': 'Hemoglobin A1c measures average blood sugar over 2-3 months'
            },
            'hypertension': {
                'marker': 'Blood Pressure (mmHg)',
                'normal': '< 120/80',
                'mild': '120-139/80-89',
                'moderate': '140-159/90-99',
                'severe': '≥ 160/100',
                'description': 'Blood pressure measurements (systolic/diastolic)'
            },
            'kidney': {
                'marker': 'eGFR (mL/min/1.73m²)',
                'normal': '≥ 90',
                'mild': '60-89',
                'moderate': '30-59',
                'severe': '15-29',
                'description': 'Estimated Glomerular Filtration Rate measures kidney function'
            },
            'heart_disease': {
                'marker': 'Risk Score (0-100)',
                'normal': '< 10',
                'mild': '10-19',
                'moderate': '20-29',
                'severe': '≥ 30',
                'description': 'Cardiovascular risk score based on multiple factors'
            },
            'obesity': {
                'marker': 'BMI',
                'normal': '< 25',
                'mild': '25-29.9',
                'moderate': '30-34.9',
                'severe': '≥ 35',
                'description': 'Body Mass Index based on height and weight'
            }
        }
        
        return ranges.get(disease, {})


if __name__ == "__main__":
    # Test the classifier
    classifier = SeverityClassifier()
    
    print("Severity Classifier Tests")
    print("=" * 60)
    
    # Test diabetes
    print("\nDiabetes Classification:")
    for hba1c in [5.5, 6.5, 8.0, 10.0]:
        severity = classifier.classify_diabetes_severity(hba1c)
        print(f"  HbA1c {hba1c}% -> {severity}")
    
    # Test hypertension
    print("\nHypertension Classification:")
    test_cases = [(115, 75), (130, 85), (150, 95), (170, 105)]
    for systolic, diastolic in test_cases:
        severity = classifier.classify_hypertension_severity(systolic, diastolic)
        print(f"  BP {systolic}/{diastolic} -> {severity}")
    
    # Test kidney disease
    print("\nKidney Disease Classification:")
    for egfr in [95, 75, 45, 20]:
        severity = classifier.classify_kidney_severity(egfr)
        print(f"  eGFR {egfr} -> {severity}")
    
    # Test heart disease
    print("\nHeart Disease Classification:")
    for risk_score in [5, 15, 25, 35]:
        severity = classifier.classify_heart_disease_severity(risk_score)
        print(f"  Risk Score {risk_score} -> {severity}")
    
    # Test obesity
    print("\nObesity Classification:")
    for bmi in [23, 27, 32, 38]:
        severity = classifier.classify_obesity_severity(bmi)
        print(f"  BMI {bmi} -> {severity}")
    
    # Test marker ranges
    print("\nMarker Ranges:")
    for disease in ['diabetes', 'hypertension', 'kidney', 'heart_disease', 'obesity']:
        ranges = classifier.get_marker_ranges(disease)
        print(f"\n{disease.upper()}:")
        print(f"  Marker: {ranges.get('marker')}")
        print(f"  Description: {ranges.get('description')}")
        print(f"  Ranges: {ranges}")
