pipeline {
  agent any
  environment {
    IMAGE   = "secureapp:${BUILD_NUMBER}"
    HOST_WS = "/opt/jenkins_home/workspace/${JOB_NAME}"
  }
  stages {
    stage('Checkout') { steps { checkout scm } }

    stage('Preparar entorno') {
      steps {
        sh '''
          python3 -m venv venv
          . venv/bin/activate
          pip install -q -r requirements.txt bandit pip-audit pytest
          mkdir -p reports && chmod 777 reports
        '''
      }
    }

    stage('Build') { steps { sh 'docker build -t $IMAGE .' } }

    stage('SAST - Bandit') {
      steps {
        catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
          sh '''
            . venv/bin/activate
            bandit -r app.py -f txt -o reports/bandit.txt; rc=$?
            cat reports/bandit.txt; exit $rc
          '''
        }
      }
    }

    stage('Dependencias - pip-audit') {
      steps {
        catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
          sh '''
            . venv/bin/activate
            pip-audit -r requirements.txt -o reports/pip-audit.txt; rc=$?
            cat reports/pip-audit.txt; exit $rc
          '''
        }
      }
    }

    stage('Test') {
      steps {
        catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
          sh '. venv/bin/activate && pytest -v'
        }
      }
    }

    stage('Deploy') {
      steps {
        sh '''
          docker rm -f secureapp || true
          docker run -d --name secureapp --network cicd-net -p 5000:5000 $IMAGE
          sleep 5
          curl -s "http://secureapp:5000/?input=hola"
        '''
      }
    }

    stage('DAST - OWASP ZAP') {
      steps {
        catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
          sh '''
            docker run --rm --network cicd-net \
              -v ${HOST_WS}/reports:/zap/wrk:rw \
              ghcr.io/zaproxy/zaproxy:stable \
              zap-full-scan.py -t "http://secureapp:5000/?input=hola" \
              -m 2 -T 8 -r zap_report.html -J zap_report.json
          '''
        }
      }
    }
  }
  post { always { archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true } }
}
