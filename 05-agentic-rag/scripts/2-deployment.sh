# Validate
az deployment sub what-if \
  --name kuvondik-practice-deployment \
  --location canadacentral \
  --template-file infra/main.bicep \
  --parameters infra/main.bicepparam

# Deploy
az stack sub create \
  --name kuvondik-practice-stack \
  --location canadacentral \
  --template-file infra/main.bicep \
  --parameters infra/main.bicepparam \
  --action-on-unmanage deleteAll \
  --deny-settings-mode none \
  --yes

# Preview
az stack sub show --name kuvondik-practice-stack
az stack sub show --name kuvondik-practice-stack --query resources -o table
az stack sub show --name kuvondik-practice-stack --query outputs
az resource list -g ai-sandbox-rg -o table